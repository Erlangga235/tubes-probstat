from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape
import zipfile

import pandas as pd


DEFAULT_SAMPEL = Path("data/processed/sampel_100_usia_18_30.csv")
DEFAULT_OUT_DIR = Path("outputs/tabel")

HEADER_TABEL = [
    "ID",
    "Usia",
    "Gender",
    "Screen Time per Hari (X) (jam)",
    "Durasi Tidur per Hari (Y) (jam)",
]

PETA_GENDER = {
    "Male": "Laki-laki",
    "Female": "Perempuan",
    "Non-binary/Other": "Lainnya",
}

CONTENT_TYPES_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    "</Types>"
)

RELS_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/>'
    "</Relationships>"
)


def siapkan_dataframe_tabel(jalur_sampel: Path) -> pd.DataFrame:
    df = pd.read_csv(jalur_sampel, dtype=str, keep_default_na=False)
    return pd.DataFrame(
        {
            HEADER_TABEL[0]: df["user_id"],
            HEADER_TABEL[1]: df["age"].astype(float).astype(int).astype(str),
            HEADER_TABEL[2]: df["gender"].map(lambda g: PETA_GENDER.get(g, g)),
            HEADER_TABEL[3]: df["screen_time_hours"],
            HEADER_TABEL[4]: df["sleep_hours"],
        }
    )


def simpan_tabel_csv(jalur: Path, df_tabel: pd.DataFrame) -> None:
    jalur.parent.mkdir(parents=True, exist_ok=True)
    df_tabel.to_csv(jalur, index=False, encoding="utf-8")


def simpan_tabel_markdown(jalur: Path, df_tabel: pd.DataFrame) -> None:
    jalur.parent.mkdir(parents=True, exist_ok=True)
    garis = [
        "| " + " | ".join(df_tabel.columns) + " |",
        "| :--- | :---: | :--- | :---: | :---: |",
    ]
    for baris in df_tabel.itertuples(index=False, name=None):
        garis.append("| " + " | ".join(baris) + " |")
    jalur.write_text("\n".join(garis) + "\n", encoding="utf-8")


def buat_sel_docx(teks: str, tebal: bool = False, latar: str | None = None, rata: str = "left") -> str:
    rpr = '<w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr>' if tebal else ""
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{latar}"/>' if latar else ""
    jc = f'<w:jc w:val="{rata}"/>'
    return (
        "<w:tc>"
        f"<w:tcPr>{shd}</w:tcPr>"
        f"<w:p><w:pPr>{jc}<w:spacing w:before=\"40\" w:after=\"40\"/></w:pPr>"
        f"<w:r>{rpr}<w:t>{escape(teks)}</w:t></w:r></w:p>"
        "</w:tc>"
    )


def simpan_tabel_docx(jalur: Path, df_tabel: pd.DataFrame) -> None:
    jalur.parent.mkdir(parents=True, exist_ok=True)
    perataan = ["left", "center", "left", "center", "center"]
    baris_xml = []
    sel_header = "".join(
        buat_sel_docx(judul, tebal=True, latar="1F4E79", rata=perataan[i])
        for i, judul in enumerate(df_tabel.columns)
    )
    baris_xml.append(f"<w:tr><w:trPr><w:tblHeader/></w:trPr>{sel_header}</w:tr>")
    for idx, baris in enumerate(df_tabel.itertuples(index=False, name=None)):
        latar = "F4F7FA" if idx % 2 == 1 else None
        sel_data = "".join(
            buat_sel_docx(nilai, tebal=False, latar=latar, rata=perataan[i])
            for i, nilai in enumerate(baris)
        )
        baris_xml.append(f"<w:tr>{sel_data}</w:tr>")
    tabel_xml = (
        "<w:tbl>"
        "<w:tblPr>"
        '<w:tblW w:w="5000" w:type="pct"/>'
        "<w:tblBorders>"
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        "</w:tblBorders>"
        "</w:tblPr>"
        + "".join(baris_xml)
        + "</w:tbl>"
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        "<w:p><w:pPr><w:spacing w:after=\"160\"/></w:pPr>"
        "<w:r><w:rPr><w:b/><w:sz w:val=\"28\"/></w:rPr>"
        "<w:t>Tabel Sampel Data Screen Time dan Durasi Tidur (Usia 18-30 Tahun, n = 100)</w:t>"
        "</w:r></w:p>"
        + tabel_xml
        + "<w:sectPr><w:pgSz w:w=\"11906\" w:h=\"16838\"/></w:sectPr>"
        "</w:body></w:document>"
    )
    with zipfile.ZipFile(jalur, "w", compression=zipfile.ZIP_DEFLATED) as arsip:
        arsip.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        arsip.writestr("_rels/.rels", RELS_XML)
        arsip.writestr("word/document.xml", document_xml)


def jalankan_buat_tabel(
    jalur_sampel: Path = DEFAULT_SAMPEL,
    direktori_keluaran: Path = DEFAULT_OUT_DIR,
) -> pd.DataFrame:
    df_tabel = siapkan_dataframe_tabel(jalur_sampel)
    jalur_csv = direktori_keluaran / "tabel_sampel_100.csv"
    jalur_md = direktori_keluaran / "tabel_sampel_100.md"
    jalur_docx = direktori_keluaran / "Tabel_ScreenTime_Tidur_Usia18-30.docx"
    simpan_tabel_csv(jalur_csv, df_tabel)
    simpan_tabel_markdown(jalur_md, df_tabel)
    simpan_tabel_docx(jalur_docx, df_tabel)
    print(f"Tabel berhasil dibuat ({len(df_tabel)} baris):")
    print(f"  - {jalur_csv}")
    print(f"  - {jalur_md}")
    print(f"  - {jalur_docx}")
    return df_tabel


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Buat tabel sampel dalam format CSV, Markdown, dan DOCX."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_SAMPEL)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    jalankan_buat_tabel(jalur_sampel=args.input, direktori_keluaran=args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
