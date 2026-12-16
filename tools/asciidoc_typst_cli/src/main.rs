//! Thin CLI adapter consuming `tools/asciidoc-typst/rust/src/` directly by path.
//!
//! Reads a JSON payload `{ "document": SafeDocument, "bibliography": [...], "assets": [...] }`
//! from `--input <path>` (or stdin), invokes `typst_writer::write_document(...)`,
//! writes the generated `.typ` file, and optionally runs `typst compile` to produce PDF.

#[path = "../../asciidoc-typst/rust/src/publication.rs"]
mod publication;
#[path = "../../asciidoc-typst/rust/src/safe_document.rs"]
mod safe_document;
#[path = "../../asciidoc-typst/rust/src/typst_font.rs"]
mod typst_font;
#[path = "../../asciidoc-typst/rust/src/typst_writer.rs"]
mod typst_writer;

use crate::publication::BibliographyEntry;
use crate::safe_document::SafeDocument;
use crate::typst_font::FontRole;
use crate::typst_writer::{write_document, Cover, PublicationStyle, WriteOptions};
use serde::Deserialize;
use std::collections::HashSet;
use std::env;
use std::fs;
use std::io::{self, Read};
use std::path::PathBuf;
use std::process::{Command, ExitCode};

#[derive(Debug, Default, Deserialize)]
#[serde(rename_all = "camelCase")]
struct CliCover {
    #[serde(default)]
    title: String,
    #[serde(default)]
    subtitle: String,
    #[serde(default)]
    author: String,
    #[serde(default)]
    translator: String,
    #[serde(default)]
    publisher: String,
    #[serde(default)]
    front_image_path: String,
    #[serde(default)]
    back_image_path: String,
}

#[derive(Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
struct CliRequest {
    document: SafeDocument,
    #[serde(default)]
    bibliography: Vec<BibliographyEntry>,
    #[serde(default)]
    assets: Vec<String>,
    #[serde(default)]
    cover: CliCover,
    #[serde(default)]
    template_id: String,
}

fn parse_args() -> Result<(Option<PathBuf>, PathBuf, Option<PathBuf>), String> {
    let mut args = env::args().skip(1);
    let mut input: Option<PathBuf> = None;
    let mut typst_out: Option<PathBuf> = None;
    let mut pdf_out: Option<PathBuf> = None;

    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--input" | "-i" => {
                let val = args.next().ok_or("Missing value for --input")?;
                input = Some(PathBuf::from(val));
            }
            "--typst-out" | "-t" => {
                let val = args.next().ok_or("Missing value for --typst-out")?;
                typst_out = Some(PathBuf::from(val));
            }
            "--pdf-out" | "-o" => {
                let val = args.next().ok_or("Missing value for --pdf-out")?;
                pdf_out = Some(PathBuf::from(val));
            }
            "--help" | "-h" => {
                return Err(
                    "Usage: asciidoc-typst-cli [--input safe_doc.json] --typst-out book.typ [--pdf-out book.pdf]"
                        .to_string(),
                );
            }
            other => return Err(format!("Unknown argument: {other}")),
        }
    }
    let typ_path = typst_out.ok_or("Required argument: --typst-out <file.typ>")?;
    Ok((input, typ_path, pdf_out))
}

fn main() -> ExitCode {
    let (input_path, typst_out, pdf_out) = match parse_args() {
        Ok(v) => v,
        Err(msg) => {
            eprintln!("{msg}");
            return ExitCode::from(2);
        }
    };

    let raw_json = match input_path {
        Some(p) => match fs::read_to_string(&p) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("Failed to read input {}: {e}", p.display());
                return ExitCode::from(1);
            }
        },
        None => {
            let mut buf = String::new();
            if let Err(e) = io::stdin().read_to_string(&mut buf) {
                eprintln!("Failed to read stdin: {e}");
                return ExitCode::from(1);
            }
            buf
        }
    };

    let req: CliRequest = match serde_json::from_str(&raw_json) {
        Ok(r) => r,
        Err(e) => {
            eprintln!("Failed to deserialize SafeDocument request JSON: {e}");
            return ExitCode::from(1);
        }
    };

    let is_ko = req.document.metadata.language.to_ascii_lowercase().starts_with("ko");
    let options = WriteOptions {
        style: PublicationStyle::from_template_id(&req.template_id),
        body_font: FontRole::Serif,
        heading_font: FontRole::Sans,
        base_font_size_pt: 10.5,
        line_height: 1.55,
        letter_spacing_em: 0.0,
        word_spacing_em: 0.0,
        paragraph_spacing_em: 0.65,
        first_line_indent_em: 0.0,
        heading_numbering: true,
        body_justification: true,
        chapter_starts_on_new_page: true,
        facing_pages: false,
        list_of_figures: true,
        list_of_tables: true,
        accent_color: Some("#1B365D"),
        page_width: "7in",
        page_height: "9.25in",
        margin_top: "0.85in",
        margin_right: "0.75in",
        margin_bottom: "0.9in",
        margin_left: "0.85in",
        toc_depth: 3,
        figure_caption: if is_ko { "그림" } else { "Figure" },
        table_caption: if is_ko { "표" } else { "Table" },
        example_caption: if is_ko { "예제" } else { "Example" },
    };

    let cover_title = if req.cover.title.is_empty() {
        req.document.metadata.title.as_str()
    } else {
        req.cover.title.as_str()
    };
    let cover_author = if req.cover.author.is_empty() {
        req.document.metadata.author.as_str()
    } else {
        req.cover.author.as_str()
    };
    let cover = Cover {
        title: cover_title,
        subtitle: req.cover.subtitle.as_str(),
        author: cover_author,
        translator: req.cover.translator.as_str(),
        publisher: req.cover.publisher.as_str(),
        front_image_path: req.cover.front_image_path.as_str(),
        back_image_path: req.cover.back_image_path.as_str(),
    };
    let assets: HashSet<String> = req.assets.into_iter().collect();

    let typst_src = match write_document(
        &req.document,
        &options,
        &assets,
        &cover,
        &req.bibliography,
    ) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("typst_writer error: {e:?}");
            return ExitCode::from(1);
        }
    };

    if let Err(e) = fs::write(&typst_out, &typst_src) {
        eprintln!("Failed to write Typst output {}: {e}", typst_out.display());
        return ExitCode::from(1);
    }

    if let Some(pdf_path) = pdf_out {
        let status = Command::new("typst")
            .arg("compile")
            .arg(&typst_out)
            .arg(&pdf_path)
            .status();
        match status {
            Ok(s) if s.success() => {}
            Ok(s) => {
                eprintln!("typst compile failed with status {s}");
                return ExitCode::from(1);
            }
            Err(e) => {
                eprintln!("typst binary unavailable ({e}); Typst source written to {}", typst_out.display());
                return ExitCode::from(3);
            }
        }
    }

    ExitCode::SUCCESS
}
