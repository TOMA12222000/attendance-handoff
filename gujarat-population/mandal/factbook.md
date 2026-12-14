# Mandal周辺の人口分布をどう読むか

## 根拠

Mandal日本企業専用工業団地の公開配置図から得た代表点（23.354490°N、72.067921°E）の周囲20 kmを検証した。特定の大都市だけに集中せず、Becharaji、Mandal町、Vitthalapur、Hansalpur Becharajiなど複数の町村に集積する。1 kmに人口保存で集約しても主な集積が残った。上位10村・町は圏内人口の約29%。

- 159,769セル中、人口の配分があるのは54,453セル（34.08%）。NoDataは105,307、明示的なゼロは9。密度上位10%への人口集中率は、正のセルだけを母集団とした場合43.22%、全セルを母集団とした場合74.53%。総人口・15～64歳とも同じ丸め値。分母の人数は両方とも圏内全体。
- 別モデルのGHS-POP R2023A・2025年・1 kmでは、円とセルとの交差面積で按分した総人口は284,391人。WorldPopより16.0%少ない。共通格子で円内に収まる1,186セルの log(1＋セル人口) のPearson相関は0.937。両モデルは集積のおおまかな位置で整合するが、差は実測値に対する誤差率ではない。
- 円内に全域が入る111村・町の人口は、2011年国勢調査で161,837人、同じ範囲の2025年WorldPopで246,910人。年次・推計法・境界の差を含み、差分だけで工業化による人口移動は判断できない。
- 衛星画像で密度別20地点と追加5地点を照合。高密度5地点は近隣に建物集積が見えたが、うち3地点は対象セルの主体が農地・道路・樹木だった。中・低密度10地点は農地主体。工場構内にも居住人口が配分された例があった。無配分5地点と明示ゼロ1地点では明瞭な住宅群を確認しなかった。25地点は全域の精度や人数を検証するものではない。

## 元データと地図の読み方

WorldPop（英国サウサンプトン大学）の Global2 R2025A v1、India 2025、Constrained、WGS 84・3秒角（赤道付近で約100 m）。行政単位の人口をランダムフォレストと建物・土地被覆等に基づき居住可能なセルへ配分する。15～64歳は公式APIの男女合算。年齢構成は行政単位の比率に依存し、村ごとの年齢構成を実測していない。

元ラスターはセル別人数。WGS 84楕円体で求めたセル面積（km²）で割って密度化し、Web Mercatorへ最近傍で再投影。平滑化なし。元の20 km円集計は測地線円とセル中心で判定。固定階級は0超～100未満、100～500未満、500～1,500未満、1,500～3,000未満、3,000～8,000未満、8,000～10,000未満、10,000～15,000未満、15,000以上（人/km²）。ゼロ・NoDataは透明。詳細図の円外も人口層を表示。

広域は2,400 × 2,295 px、詳細は2,400 × 2,182 px。各透過PNGとGeoTIFFの外縁・投影は範囲ごとに共通。JSONのEPSG:3857外縁を使い、四隅は緯度・経度の順。GeoTIFFは表示用密度であり、セル値を単純合計して人数を求めることはできない。公開素材の変更は地域切り出し・密度化・再投影・着色で、元データは下記の公式提供元から取得できる。

確認済みなのは主要集積の位置と分布傾向。個別の100 mセルの実人数・村ごとの年齢構成は未検証。Mission Antyodayaは同一村コードで比較できる人口表を確認できなかった。

## 出典

- [WorldPop 総人口](https://hub.worldpop.org/doi/10.5258/SOTON/WP00839) ・ [年齢・性別](https://hub.worldpop.org/geodata/summary?id=104815) ・ [API](https://api.worldpop.org/v3/documentation) ・ [リリース仕様](https://data.worldpop.org/repo/prj/Global_2015_2030/R2025A/doc/Global2_Release_Statement_R2025A_v1.pdf) ・ [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [GHS-POP](https://human-settlement.emergency.copernicus.eu/ghs_pop2023.php) ・ [2011年国勢調査](https://censusindia.gov.in/census.website/en/data/population_finder) ・ [JETRO配置図](https://www.jetro.go.jp/ext_images/world/asia/in/industrial_park/pdf/Mandal_202504.pdf) ・ [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer)
