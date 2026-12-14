# マンダル工業団地の運河・標高・浸水リスク

公開情報による一次評価｜2026年12月14日｜Mandal-Ukardi Industrial Estate（GIDC、日本企業専用工業団地）

## 結論

**運河の水位が団地の造成高を上回るかは未確認。現地確認は、北西境界から約150 mの西側水路と団地の雨水放流口を優先する。** 団地の暫定範囲は約156 ha、Copernicus GLO-30による地表面標高は平均約39 m。南東側のKharaghoda Branch Canalは境界から約2.04 kmで、最短断面の近傍陸地と境界の地表面標高はいずれも約39 m。標高差が小さく、溢水・破堤時の敷地への流入は水位、堤防、道路横断部、微地形の調査が必要。 [JETRO区画図](https://www.jetro.go.jp/ext_images/world/asia/in/industrial_park/pdf/Mandal_202504.pdf)・[Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)

## 水系と標高

| 水系・断面 | 境界まで | 水系側の最短点（北緯・東経） | 陸側DSM / 団地境界DSM | 解釈 |
|---|---:|---|---:|---|
| 西側水路（名称未確認、A） | 約150 m | 23.35970, 72.05590 | 38.6 / 39.8 m | 団地北西端との最短線。外側陸地は境界より約1 m低く、地形だけでは明瞭な高低差を確定できない |
| Kharaghoda Branch Canal（B） | 約2.04 km | 23.32876, 72.08263 | 39.4 / 39.2 m | 近傍陸地は団地平均より約0.5 m高い。線上の陸地は約39–40 m |
| Zinzuwada Branch Canal（C） | 約8.72 km | 23.43266, 72.02535 | 41.1 / 39.8 m | 8 km圏外の北西側を延長調査。近傍陸地は団地平均より約2 m高い。途中の表面には約37–44 mの起伏がある |
| 西側水路・団地中央方向（D） | 約400 m | 断面測点CSVを参照 | 38.8 / 39.3 m | 中央方向にも緩い低地が連なる。敷地への逆流可否には放流口と水路の同時水位が必要 |
| 最寄りのOSM水面 | 暫定境界と交差 | 23.34985, 72.06543 ほか | 未確認 | 水面が3件交差。南西端付近などに分布。用途・水位・放流経路は未確認 |

陸側DSMは水路中心から団地方向へ離れた3～4画素の中央値（Aは60–120 m、B～Dは90–180 m）。表の小数は取得値と照合するために残した。団地1,783セルの最小37.5 m、最大42.0 m、平均39.0 m、中央値38.9 m、10–90パーセンタイル38.4–39.5 m。代表点は約39 mで暫定情報の約40 mと整合する。Ukardi村の公開住所座標では約40 mで、44 mの初期情報との比較には元の測点と標高基準が必要。VithalapurのOSM集落点は約43 m。 [Ukardi公開座標](https://www.mapsofindia.com/pincode/india/gujarat/ahmedabad/ukardi.html)・[Vithalapur](https://www.openstreetmap.org/node/617194918)・[Copernicus DEM製品仕様](https://docs.terrabyte.lrz.de/datasets/dem/cop-dem/)

**西側水路（名称未確認）。** 取得済みのOSMとEsri衛星画像で流路を再照合した。OSMの無名河川2区間（way 1581261762、1581259311）は端点を共有する。流路はVithalapurの東縁を通り、団地北西端に近づいた後、団地の西側を南西に延びる。最短は暫定境界側の北緯23.35977度・東経72.05736度から、水路中心線の北緯23.35970度・東経72.05590度までの約150 m。水路側の最短点は東西道路の橋梁交差部から約30–40 m南にあり、さらに南西側に州道SH7の橋がある。州水利部の入札にはSuraj–Dabhsar–Odhav–Solgam DrainのVithalapur Ch. 25.450 kmとある。測点の座標や公式線形が得られず、この水路の名称は未確認。 [OSM最寄り区間](https://www.openstreetmap.org/way/1581261762)・[OSM接続区間](https://www.openstreetmap.org/way/1581259311)・[東西道路の橋梁](https://www.openstreetmap.org/way/1581261761)・[Vithalapur橋梁入札](https://tenders.infralens.in/tender/10-of-2026-27-348461)・[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)

## 河川氾濫とNoDataの検証

JRC / CEMS-GloFAS v2.1.2のFlood Hazard Classificationを深さデータとは別に検証した。配布元の100年・500年の分類GeoTIFF（ID184_N30_E70）から対象地域の既存切り出しと同じセルを読み出し、元グリッド位置、NoDataメタデータ、全セルの値が保存済みデータと一致することを確認した。面積を持って暫定敷地と交差する元の約90 mセルを、再サンプリングせずに集計した。 [データ辞書](https://cgiar-climate-data-hub.github.io/catalog/jrc-glofas/)・[配布元の分類仕様](https://source.coop/nlebovits/jrc-glofas/README.md)・[100年分類原本](https://data.source.coop/nlebovits/jrc-glofas/hazard-rp100/ID184_N30_E70/ID184_N30_E70_RP100_depth_reclass.tif)・[500年分類原本](https://data.source.coop/nlebovits/jrc-glofas/hazard-rp500/ID184_N30_E70/ID184_N30_E70_RP500_depth_reclass.tif)

| 暫定敷地と交差するセル | 100年確率 | 500年確率 |
|---|---:|---:|
| 浸水なし（分類値0） | 0 | 0 |
| 浸水あり（分類値1–4） | 0 | 0 |
| 分類NoData（値255） | **247** | **247** |
| 浸水深NoData（値−9999） | **247** | **247** |
| 浸水深が正のセルとの交差面積 | 0 ha | 0 ha |

**247セルがNoDataである理由は、配布元のラスターで敷地に有効な深さや分類値が格納されていないため。** 敷地は配布タイルの範囲内にあり、既存の切り出し処理でも原値が保持されている。代表点も分類値255。取得した調査地域の小範囲では、分類の有効値はClass 1・2のみで、正の浸水深があるセルと一致した。Class 0はこの範囲に存在しない。敷地上に恒常水域または過大深度のフラグはなかった。モデル上で敷地セルに値が付かなかった個別理由は、公開資料から確定できない。敷地の浸水深は未算定。 [データ辞書](https://cgiar-climate-data-hub.github.io/catalog/jrc-glofas/)・[CEMSの計算対象河川](https://confluence.ecmwf.int/pages/viewpage.action?navigatingVersions=true&pageId=340780077)

敷地を外側に50 m広げても正の浸水深セルとの重複は0 ha。最寄りの正値セルまで両ケースとも約710 m。同製品は主に上流集水面積が約500 km²以上の河川を対象とする。西側水路の氾濫、運河の溢水・破堤、豪雨による内水は個別評価が必要。 [CEMSの計算対象河川](https://confluence.ecmwf.int/pages/viewpage.action?navigatingVersions=true&pageId=340780077)

## 運河溢水・破堤

SSNNLはKharaghodaとZinzuwadaの本線取水測点をそれぞれ292.398 km、301.041 kmと公表。GIDC事業の施工者はKharaghodaからの20 MLD用水管、土堤式貯水池、ポンプ場を記載。用水供給は管路経由で、用水設備と近傍のOSM水面の対応は未確認。**対象区間のFSL、MWL、運河底面、堤防天端、団地のFGLはいずれも未確認**。SSNNL、MBSIRの環境審査資料、GIDC公開情報、入札記録で対象区間の値を探索した。設計値と実測値が得られたら、測量原点・水準点・標高基準を確認し、同一基準で団地境界と最低造成面に照合する。 [SSNNLの支線運河表](https://demo.ssnnl.in/branch-canals.aspx)・[インド環境省のMBSIR環境許可資料](https://environmentclearance.nic.in/writereaddata/Form-1A/EC/011520201EC21-75-2018.PDF#page=4)・[用水設備施工実績](https://jalaramprojects.in/water-supply/)

二次元の地形確認では、約90 m幅の中央値フィルターをかけたDSM上で、各断面の周囲600 mを探索し、陸側から団地境界近傍まで標高の低いセルがつながるしきい値を1 m刻みで計算した。A・Dは約39 m、Bは約41 m、Cは約42 m。これらはセルの接続標高であり、水位の推定には使っていない。Kharaghodaから団地への一様な下り勾配は確認できず、西側水路から見た地形的な余裕も小さい。道路や堤防の連続性、開口部、越流水量、流入方向と到達時間は未確認。

## 豪雨・雨水排水

半径1、3、7 kmの地表面に平面を近似すると、いずれも南西～西南西に向け約1 m/km低下する。敷地外500 m以内でも北・東の代表的な表面が南・西より約1 m高い傾向。大まかな自然排水の候補は南・西だが、敷地周辺は平坦で、排水方向は造成高、微小な道路盛土、暗渠、放流時の背水に左右される。平滑化DSMで深さ2 m以上かつ連続4画素以上（八近傍）の大きな窪地候補は敷地と外側500 mで検出されなかった。水面周辺、道路・区画内の浅い窪地、排水能力を超える雨量に伴う滞留は残る。

OSMでは西側水路の州道SH7橋梁が確認できる。断面C・Dで交差する主要道路も図示した。橋・側溝・横断暗渠の底高、通水断面、有効開口、閉塞や逆流の状況は未確認。MBSIR開発計画の雨水系統は計画段階の資料で、団地の竣工系統と容量は未確認。2025年9月にはVithlapurの農地排水の問題が報道された。団地内の浸水履歴は未確認。 [州道SH7橋梁OSM](https://www.openstreetmap.org/way/1581261755)・[MBSIR雨水排水計画](https://assets-global.website-files.com/5d70c9269b8d7bd25d8b1696/5dbfefc9652dea5c51042731_8_MBSIR_DP_Report-1_English.pdf#page=61)・[Vithlapurの報道](https://timesofindia.indiatimes.com/city/ahmedabad/waterlogging-woes-spilling-over-into-violence-in-gujarat-villages/articleshow/123837152.cms)

## 精度と追加確認

- 水平座標はWGS84、距離・面積はWGS 84 / UTM 43N。境界は2025年4月のJETRO区画図をEsri World Imageryの道路交点・曲がり点など6点で位置合わせした暫定ポリゴン。照合点での残差は画像上の約2.2画素（約7–8 m）。境界全体の測量精度と法的境界は未確認。距離は流路中心線または水面の外周と暫定境界の最短距離。 [JETRO区画図](https://www.jetro.go.jp/ext_images/world/asia/in/industrial_park/pdf/Mandal_202504.pdf)・[Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)・[OpenStreetMap著作権・ODbL](https://www.openstreetmap.org/copyright)
- GLO-30は約30 mメッシュの地表面モデル（DSM）。高さの基準はEGM2008ジオイド（EPSG:3855）。製品仕様の絶対鉛直精度は4 m未満（90%線形誤差）。建屋、植生、橋、取得後の造成が影響するため、数m差の高低や個別堤防高・排水管の勾配を判断するには現況測量が必要。 [製品資料](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)・[鉛直精度仕様](https://docs.terrabyte.lrz.de/datasets/dem/cop-dem/)
- **SSNNL・州灌漑部門**に、最近接区間のFSL・MWL・平時／雨期運用水位、運河底・堤防天端・余裕高、樋門位置、破堤・越流履歴を確認。西側排水路の公式中心線とVithalapur Ch. 25.450 kmの断面・高水位・橋梁図も取得する。
- **GIDC・各区画の管理者**に、測量境界、FGLと最低床面高、道路縦横断、集水域、竣工排水図、放流先と吐口・側溝・暗渠底高、逆止弁、調整池の貯留容量、過去の浸水深と継続時間を確認。現地では西側水路、州道横断部、南西側の水面と放流口を一つの水準網でつなぐ。 [GIDC窓口一覧](https://gidc.gujarat.gov.in/Pages/Contents/Contactus)

## スライド掲載用のメッセージラインと脚注

**メッセージライン**

> マンダル工業団地の平均地表面標高は約39 m。北西境界から約150 mに西側水路があり、近傍の陸地もほぼ同じ高さのため、水路の高水位と団地の放流口・排水能力を優先確認する。

**標高図の脚注**

> 団地境界はJETRO区画図とEsri衛星画像に基づく暫定値。距離は境界から水路中心線までの最短値。標高はCopernicus GLO-30の地表面値（約30 m、EGM2008）。水路周辺の標高は団地側陸地の測点中央値。西側水路の名称、運河水位と造成後敷地標高は未確認。水路線形はOpenStreetMap。

**洪水図の脚注**

> JRC / CEMS-GloFAS v2.1.2の100年・500年洪水分類では、敷地に交差する247セルすべてがNoData（255）で、浸水なし（Class 0）の記録は0セル。浸水深が正のセルとの重複は両ケースとも0 ha。西側水路の氾濫、運河の溢水・破堤、豪雨による内水は別途評価。

## 成果物と再現方法

- [標高ヒートマップ](elevation.png) ／ [地形断面](profiles.png) ／ [100年・500年河川洪水図](flood_hazard.png)
- [Google Earth用KML](mandal_ukardi.kml) ／ [GIS用GeoJSON](features.geojson) ／ [調査結果CSV](results.csv) ／ [断面測点CSV](profile_samples.csv) ／ [計算値JSON](metrics.json)
- [Python分析スクリプト](analyze.py)と同梱の `data/` を同じ構成で配置。Python 3.12で `python -m pip install numpy rasterio shapely pyproj scipy matplotlib` の後に `python analyze.py` を実行すると、図・表・GISファイルを再生成する。WindowsではYu Gothicを使用。ほかの環境では日本語フォントのパスを `MANDAL_JP_FONT` に指定できる。
- `data/` には取得した対象地のラスター切り出し、OSMスナップショット、境界の位置合わせ点と区画図のトレース座標を保存。標高原本はAWSのGLO-30 E071・E072タイル、洪水原本はSource CooperativeのID184_N30_E70（深さ、分類、恒常水域、過大推計マスク）。OSMはOverpassで23.27–23.44°N、71.96–72.16°Eを抽出（2026-12-14 08:33 UTCのベース）。 [AWS Copernicus DEM](https://registry.opendata.aws/copernicus-dem/)・[洪水ラスターとデータ辞書](https://cgiar-climate-data-hub.github.io/catalog/jrc-glofas/)・[Overpass API](https://overpass-api.de/)

