# Reference data

The existing Orphadata disease-to-phenotype file is stored locally at
`data/raw/en_product4.xml`. Its release and download date are unconfirmed.

SHA-256 recorded on 2026-12-31

    1a5957e3a86bc5ec2d0556729a53baa8bfc08a2411c1456cd513e3de86f2d5de

The working sample in `data/processed/disease_catalogue.json` contains the
first ten usable profiles. Both files stay outside Git and the image.

## 2027-01-02 — A16 verification

The local XML still matches the recorded SHA-256. The derived ten-profile
catalogue used for Jaccard v1 has SHA-256

    1adb577f17f09e836b62d19f6981dc78ca2122cc015ae1cc9204fb0bbe391bd1

The Phase A acceptance command uses fixtures and requires neither file.

## B1 — GRCh38 snapshot acquired 2027-01-02 UTC

Each linked filename is stored under `data/raw/`. The index inherits the paired VCF release.

| File and source | Release | Bytes | SHA-256 |
|---|---|---:|---|
| [clinvar.vcf.gz](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/clinvar.vcf.gz) | GRCh38 2026-12-28 | 202555212 | `07b38748dea10d07dbd2a49b39fc6cd405af0b3f6f8184172ac2f0c59606c667` |
| [clinvar.vcf.gz.tbi](https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/clinvar.vcf.gz.tbi) | GRCh38 2026-12-28 | 612304 | `466160f73bd9cb7d412d9e630d4f1940d3c29656292e5ed48302b107109c81db` |
| [hp.obo](https://github.com/obophenotype/human-phenotype-ontology/releases/download/v2026-12-09/hp.obo) | hp/releases/2026-12-09 | 10958642 | `af1b95a96840e915d9560005d736443c106d3fc6274f1e88b4536e8089ea53b4` |
| [en_product4.xml](https://www.orphadata.com/data/xml/en_product4.xml) | 2026-12-14 | 65363993 | `1a5957e3a86bc5ec2d0556729a53baa8bfc08a2411c1456cd513e3de86f2d5de` |
| [en_product6.xml](https://www.orphadata.com/data/xml/en_product6.xml) | 2026-12-14 | 36284822 | `0cc79a5415d59757ba15c559be18cb79bb620a3c08ff0f2773dd978eb7cecc87` |

The B1 download of Product 4 matched the prototype byte for byte. Its
original acquisition date remains unknown. The registry uses the B1
acquisition date. The HPO release URL was resolved from the official OBO
redirect. The NCBI VCF also matched the publisher's MD5 checksum.

The [Orphadata genes page](https://sciences.orphadata.com/genes/) listed
4,270 entries when reviewed. The downloaded XML declares 4,272 disorders
and contains 4,272 distinct OrphaCodes with associations. Use the actual
file hash and count for reproducibility. The reason for the difference
is unconfirmed. Reconcile this during the disease-gene loader checks.
