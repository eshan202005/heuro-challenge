# GIBS satellite files: start here

This folder contains original NASA GIBS browse images, supporting catalogues, acquisition receipts, and two rejected product-metadata responses.

## Open the images

- [True colour: 1 October 2026](MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-01_20261211T160037255706Z.png)
- [True colour: 15 October 2026](MODIS_Terra_CorrectedReflectance_TrueColor_2026-10-15_20261211T155716371311Z.png)
- [Rolling eight-day NDVI browse: 15 October 2026](MODIS_Terra_NDVI_8Day_2026-10-15_20261211T155716371311Z.png)
- [NDVI legend](MODIS_Terra_NDVI_8Day_legend_20261211T155716371311Z.png)

These are browse references. They do not provide an exact numeric parcel NDVI; that field remains null.

## Valid XML supporting information

The WMS and WMTS catalogues are large. If GitHub cannot preview one, select **Raw** or **Download raw file**. An inline-preview limit does not imply invalid XML.

- [WMS catalogue](wms_capabilities_20261211T155447279001Z.xml)
- [WMTS catalogue](wmts_capabilities_20261211T155954049882Z.xml)
- [NDVI colour map](NDVI_colormap_v1_3_20261211T160037255706Z.xml)

## Why two product-metadata downloads are HTML

The advertised product-metadata requests returned HTML directory listings instead of XML product descriptions. We retained their original response bytes as rejected evidence. Their extensions were corrected from `.xml` to `.html` so they no longer misleadingly open as malformed XML:

- [Rejected true-colour metadata response](MODIS_Terra_CorrectedReflectance_TrueColor_product_metadata_20261211T155716371311Z.html)
- [Rejected NDVI metadata response](MODIS_Terra_NDVI_8Day_product_metadata_20261211T155716371311Z.html)

Their adjacent receipts record the original filename, corrected filename, reason, and unchanged SHA-256. They remain excluded from usable product-metadata extraction. This correction does not manufacture missing metadata or change scientific measurements.

[Every file and receipt explained](FILE_GUIDE.md)
