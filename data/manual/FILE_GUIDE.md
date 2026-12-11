# Checked manual transcription

ownership_shares.csv contains 16 numbered rows copied from the fraction and area-share columns on page 1 of the saved original Bhulekh PDF. It is a project-created transcription, not an API response.

| Column | Easy meaning |
| --- | --- |
| source_order | The numbered current-holder position in the PDF and readable record |
| numerator | Top number of the recorded share fraction |
| denominator | Bottom number of the recorded share fraction |
| area_ha | Recorded area attributed to that holder, in hectares |

The source is data/raw/bhulekh/mataur_118661_khasra_798_khatauni_2026-12-11.pdf, page 1. The sources table links this transcription to that parent PDF. The script checks that all 16 positions exist, fractions total one, each area matches its fraction, and area shares total the parcel's recorded area. It does not infer current holders from historical orders.
