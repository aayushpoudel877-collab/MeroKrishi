# Nepal agriculture yearbook observations — attribution and provenance

## Dataset

File: `nepal_agriculture_yearbook_observations_2023_2025.csv`

The file is a verbatim CSV copy of the `data/observations.csv` table from Nepal Open Farm Data, pinned to source commit:

https://github.com/ashiskharel/nepal-open-farm-data/tree/82f077ae5fb3a6dcf9edf4b3d75b674815db4763

The upstream project states that the observations were extracted from the text layer of the Ministry of Agriculture and Livestock Development's *Statistical Information on Nepalese Agriculture* yearbooks 2080/81 (2023/24) and 2081/82 (2024/25). Its table contains earlier fiscal-year series reprinted in those books, so coverage in the CSV is 2010/11 through 2024/25, not only the two newest years.

## Official publications

- MoALD 2080/81 (2023/24): https://moald.gov.np/content/307/statistics-information-on-nepalese-agriculture-2080-81/
- MoALD 2081/82 (2024/25): https://moald.gov.np/content/500/statistics-information-on-nepalese-agriculture-2081-82/
- MoALD statistics index: https://moald.gov.np/category/statistics-related-to-agriculture/

## License and attribution

The upstream compilation declares the tables and documentation under **Creative Commons Attribution 4.0 International (CC BY 4.0)**: https://creativecommons.org/licenses/by/4.0/

Attribution: Figures from the Ministry of Agriculture and Livestock Development, Government of Nepal; extracted and compiled by Nepal Open Farm Data contributors; copied into MeroKrishi for academic research.

The official yearbook remains the authoritative record. This is a third-party extract, not a direct ministry-issued CSV. Review rows with a non-empty `qa_note` against the cited PDF page before quoting them. Missing cells are omitted, not zero.

Retrieved and copied: 2026-12-02.
