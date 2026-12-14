# グジャラート州・人口分布分析（公開資料）

更新日 2026年12月14日 ／ 人口データ 2025年推計

## Ahmedabad中心部の表示例

西端72.51°E、南端22.99°N、東端72.66°E、北端23.09°Nの矩形を集計した。市全域の人口とは集計範囲が異なる。

| 区分 | 2025年推計人口 |
|---|---:|
| 総人口 | 1,905,533人 |
| 15～64歳人口 | 1,348,209人 |

## データと方法

WorldPop（サウサンプトン大学）の Global2 R2025A v1、India 2025、Constrained、3秒角の居住人口推計。行政単位の人口を、建物や土地被覆等を使って居住可能なセルに配分するモデル。15～64歳はWorldPop APIの男女合算値。矩形内に中心が入る元セルの人数を加算し、CSVに丸め前と整数表示を収録した。

人口密度は元のセル人数を地表面積（km²）で割った値。固定階級の境界は100、500、1,500、3,000、8,000、10,000、15,000人/km²。ゼロとNoDataは透過。居住人口には推計・配分方法の不確かさがあり、各セルで人数を実測したデータではない。

## 重ね合わせ

透過PNGとGeoTIFFは900 × 652 px、Web Mercator（EPSG:3857）で位置合わせ済み。georeference.jsonに四隅と投影座標を収録。完成図は表示用。GeoTIFFの値は表示用密度で、単純合計で人数を求めることはできない。

## 出典・帰属

人口データはWorldPop / University of Southampton、CC BY 4.0。Ahmedabad中心部の切り出し、密度変換、再投影、着色を行った。

- [WorldPop 総人口データ](https://hub.worldpop.org/doi/10.5258/SOTON/WP00839)
- [WorldPop 年齢・性別人口](https://hub.worldpop.org/geodata/summary?id=104815)
- [WorldPop API仕様](https://api.worldpop.org/v3/documentation)
- [WorldPop Global2 リリース仕様](https://data.worldpop.org/repo/prj/Global_2015_2030/R2025A/doc/Global2_Release_Statement_R2025A_v1.pdf)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Google地理データ利用条件](https://www.google.com/permissions/geoguidelines/)
