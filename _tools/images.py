"""Image inventory: (source path relative to SRC_ROOT, slug, set, work key, caption).

Sets
  portrait   形象照 (comp card, hero, profile)
  editorial  時尚・形象平面
  sport      運動・瑜珈・高爾夫
  qipao      旗袍平面
  bridal     婚紗・花藝造型
  stage      選美・印度舞蹈
  character  特殊造型
  hand       手部模特兒
  still      廣告劇照
  work       作品頁專用（不進相簿），含藝人提供、已裁掉平台介面的截圖

Left out on purpose: screenshots with platform UI (Instagram / Facebook / web
pages), composite cards made for print (MD Card, 手模MDcard, 時裝.jpg,
Biore防曬.jpg), program captures with heavy overlays (小資女 series) and
試鏡篩選錄取.jpg (private chat capture).
"""

IMAGES = [
    # ---------------------------------------------------------------- portrait
    (r"試鏡照_\0U3A2780.jpg", "p-cape-1", "portrait", None, "形象照｜白色披肩"),
    (r"試鏡照_\0U3A2812-編輯-編輯.jpg", "p-cape-2", "portrait", None, "形象照｜白色披肩"),
    (r"試鏡照_\0U3A2912-編輯.jpg", "p-rouge-1", "portrait", None, "形象照｜點點洋裝"),
    (r"試鏡照_\0U3A2932.jpg", "p-rouge-2", "portrait", None, "形象照｜印花洋裝"),
    (r"試鏡照_\0U3A2670-編輯.jpg", "p-white-full", "portrait", None, "形象照｜白色洋裝全身"),
    (r"試鏡照_\IMG_9339.JPG", "p-profile-side", "portrait", None, "側臉｜素顏感"),
    (r"試鏡照_\IMG_9340.JPG", "p-profile-white", "portrait", None, "半身｜白 T"),
    (r"試鏡照_\IMG_9187.JPG", "p-camel", "portrait", None, "半身｜駝色上衣"),
    (r"試鏡照_\img_9188__11.jpg", "p-camel-full", "portrait", None, "全身｜駝色洋裝"),
    (r"試鏡照_\IMG_0431.JPG", "p-orange", "portrait", None, "半身｜橘色洋裝"),
    (r"試鏡照_\2.JPG", "p-orange-2", "portrait", None, "半身｜橘色洋裝"),
    (r"試鏡照_\IMG_0462.jpeg", "p-mint", "portrait", None, "半身｜薄荷針織"),
    (r"試鏡照_\IMG_8279.JPG", "p-cream", "portrait", None, "全身｜米白針織"),
    (r"試鏡照_\S__106258659_0.jpg", "p-blouse", "portrait", None, "半身｜白襯衫"),
    (r"試鏡照_\S__56541240.jpg", "p-pink", "portrait", None, "半身｜粉色削肩"),
    (r"試鏡照_\邱采妮36.jpg", "p-pink-full", "portrait", None, "全身｜粉色洋裝"),

    # ---------------------------------------------------------------- editorial
    (r"知性女_\IMG_3889.JPG", "e-pink-sofa", "editorial", None, "居家生活感｜平面"),
    (r"知性女_\封面.jpg", "e-cover", "editorial", None, "自然光｜形象"),
    (r"特殊造型_\邱采妮 (5).jpg", "e-floral-jump", "editorial", None, "印花洋裝｜動態平面"),
    (r"手模_\img_1412__1E.jpg", "e-jewel-portrait", "editorial", None, "珠寶形象｜平面"),
    (r"政府_\政府小刊.jpg", "e-agri-cover", "editorial", None, "政府刊物封面"),
    (r"民生用品_\IMG_1078.JPG", "e-casual", "editorial", None, "休閒穿搭｜平面"),

    # ---------------------------------------------------------------- sport
    (r"律動_\img_0565.jpg", "s-yoga-split", "sport", None, "瑜珈｜劈腿伸展"),
    (r"律動_\img_0569.jpg", "s-yoga-dancer", "sport", None, "瑜珈｜舞王式"),
    (r"律動_\img_0566__1.jpg", "s-yoga-triangle", "sport", None, "瑜珈｜三角式"),
    (r"律動_\img_0568__1.jpg", "s-yoga-stand", "sport", None, "瑜珈｜站姿"),
    (r"律動_\IMG_3269.JPG", "s-yoga-duo", "sport", None, "瑜珈｜雙人"),
    (r"律動_\b0cd54a4-219f-4d6e-9a5e-1866c31225e2.jpg", "s-yoga-home", "sport", None, "瑜珈｜居家"),
    (r"律動_\87380A44-D583-481D-8AE3-6DA800DE6769.jpg", "s-yoga-red", "sport", None, "瑜珈｜東方印象"),
    (r"律動_\IMG_6009.JPG", "s-befit-1", "sport", None, "健身器材｜BEFIT"),
    (r"律動_\IMG_6010.JPG", "s-befit-2", "sport", None, "健身器材｜BEFIT"),
    (r"律動_\TB-362-1.jpg", "s-tokuyo", "sport", "tokuyo", "Tokuyo｜健身器材平面"),
    (r"律動_\img_7180E.jpg", "s-golf-swing", "sport", None, "高爾夫｜揮桿"),
    (r"律動_\img_7390.jpg", "s-golf-green", "sport", None, "高爾夫｜球場"),
    (r"律動_\img_0313.jpg", "s-golf-putt", "sport", None, "高爾夫｜推桿"),
    (r"律動_\01E7893F-E518-420C-A815-739F38DEC817.jpg", "s-golf-pink", "sport", None, "高爾夫｜粉色球裝"),
    (r"律動_\S__63717611.jpg", "s-golf-catalog", "sport", None, "高爾夫服飾｜型錄"),

    # ---------------------------------------------------------------- qipao
    (r"特殊造型_\旗袍平面\IMG_3127.JPG", "q-hall", "qipao", None, "旗袍｜書房"),
    (r"特殊造型_\旗袍平面\IMG_2151.JPG", "q-headpiece", "qipao", None, "旗袍｜頭飾"),
    (r"特殊造型_\旗袍平面\IMG_2142.JPG", "q-blossom", "qipao", None, "旗袍｜迎春"),
    (r"特殊造型_\旗袍平面\IMG_3126.JPG", "q-fan-round", "qipao", None, "旗袍｜團扇"),
    (r"特殊造型_\旗袍平面\1.jpg", "q-magnolia", "qipao", None, "旗袍｜玉蘭"),
    (r"特殊造型_\旗袍平面\2.jpg", "q-fan", "qipao", None, "旗袍｜摺扇"),

    # ---------------------------------------------------------------- bridal
    (r"特殊造型_\img_3882.jpg", "b-flora", "bridal", None, "花藝造型｜婚紗"),
    (r"特殊造型_\img_3885.jpg", "b-garden", "bridal", None, "花園婚紗"),
    (r"特殊造型_\img_3886__1.jpg", "b-lace", "bridal", None, "蕾絲婚紗"),
    (r"特殊造型_\(23).jpg", "b-gown", "bridal", None, "白紗｜棚拍"),

    # ---------------------------------------------------------------- stage
    (r"特殊造型_\印度舞蹈\img_2411.jpg", "st-dance-1", "stage", None, "印度舞蹈｜舞台"),
    (r"特殊造型_\印度舞蹈\img_1943.jpg", "st-dance-2", "stage", None, "印度舞蹈｜舞台"),
    (r"特殊造型_\印度舞蹈\S__52797542.jpg", "st-dance-studio", "stage", None, "印度舞蹈｜棚拍"),
    (r"特殊造型_\印度舞蹈\img_1907.jpg", "st-crown-1", "stage", None, "2018 形象美后冠軍"),
    (r"特殊造型_\印度舞蹈\img_1914.jpg", "st-crown-2", "stage", None, "2018 形象美后加冕"),

    # ---------------------------------------------------------------- character
    (r"特殊造型_\messageImage_1623244746798.jpeg", "c-blonde", "character", None, "金髮造型｜喜劇表演"),
    (r"特殊造型_\img_4268.jpg", "c-rouge", "character", None, "暗黑童話造型"),
    (r"特殊造型_\T_QOlN8Q.jpeg", "c-night", "character", None, "電影感｜夜景"),
    (r"特殊造型_\_usJ2NCe.jpeg", "c-poster", "character", None, "電影海報感"),

    # ---------------------------------------------------------------- hand
    (r"手模_\img_7191.jpg", "h-jy-ear", "hand", None, "珠寶手模｜耳際"),
    (r"手模_\img_0427.jpg", "h-jy-ring", "hand", None, "珠寶手模｜戒指"),
    (r"手模_\S__79953928.jpg", "h-emerald", "hand", None, "珠寶手模｜祖母綠"),
    (r"手模_\img_4155__2.jpg", "h-diamond-1", "hand", None, "鑽石手模｜情人節"),
    (r"手模_\img_4158__1E.jpg", "h-diamond-2", "hand", None, "鑽石手模"),
    (r"手模_\img_4161__1.jpg", "h-mono", "hand", None, "黑白｜珠寶手模"),
    (r"手模_\新加坡飾品 (1).jpg", "h-sg-1", "hand", None, "新加坡飾品"),
    (r"手模_\新加坡飾品 (2).jpg", "h-sg-2", "hand", None, "新加坡飾品"),
    (r"手模_\新加坡飾品 (3).jpg", "h-sg-3", "hand", None, "新加坡飾品"),
    (r"手模_\89CF3308-3AD2-49F4-ABBC-E863D75F0FB4.jpg", "h-kirin", "hand", "kirin", "KIRIN 午後の紅茶"),
    (r"手模_\IMG_9983.PNG", "h-biore-spray", "hand", "biore_spray", "Bioré 水霧防曬"),
    (r"手模_\S__95748209.jpg", "h-biore-uv", "hand", "biore_water", "Bioré UV 防曬"),
    (r"手模_\Albion日本化妝水.jpg", "h-lbion", "hand", "lbion", "日本化妝水"),
    (r"手模_\img_2780E.jpg", "h-nivea", "hand", "nivea21", "妮維雅 護手霜"),
    (r"手模_\img_2794__1.jpg", "h-nivea-portrait", "hand", "nivea21", "妮維雅｜平面"),
    (r"手模_\img_1312E.jpg", "h-clorox", "hand", "clorox", "高樂氏 清潔劑"),
    (r"手模_\8CD2D717-9C47-4E2E-BD6A-035DF4292C56.png", "h-bosch-1", "hand", "bosch", "BOSCH 洗碗機"),
    (r"手模_\img_6293E.jpg", "h-bosch-2", "hand", "bosch", "BOSCH 洗碗機"),
    (r"手模_\7-11咖啡酒.HEIC", "h-prima-jw", "hand", "citycafe_jw", "CITY PRIMA × Johnnie Walker"),
    (r"手模_\img_2824__1E.jpg", "h-711-tea-1", "hand", None, "7-ELEVEN 提草茶 × 慕夏"),
    (r"手模_\img_3665E.jpg", "h-711-tea-2", "hand", None, "7-ELEVEN 提草茶｜平面"),
    (r"手模_\img_6076__2E.jpg", "h-oil", "hand", None, "精油｜手部特寫"),
    (r"手模_\S__79953929.jpg", "h-gift", "hand", None, "禮盒｜手部特寫"),
    (r"手模_\6 三人聖誕.jpg", "h-xmas", "hand", None, "聖誕餐桌｜平面"),
    (r"手模_\蜜妮防曬乳液 .JPG", "h-set-biore", "hand", "biore_water", "拍攝現場｜蜜妮防曬"),
    (r"手模_\開架式粉底液.jpg", "h-set-foundation", "hand", None, "拍攝現場｜粉底液"),

    # ---------------------------------------------------------------- still
    (r"知性女_\polish_save1.jpg", "x-uniqlo", "still", "uniqlo", "UNIQLO AIRism"),
    (r"知性女_\IMG_4776.PNG", "x-uniqlo-2", "still", "uniqlo", "UNIQLO AIRism｜都市篇"),
    (r"知性女_\3859BE06-65BE-4B70-8F67-67D02A84B790.jpg", "x-exec", "still", None, "都會知性｜劇照"),
    (r"知性女_\IMG_6906.jpg", "x-beauty", "still", None, "保養品｜劇照"),
    (r"食品_\IMG_6909.jpg", "x-px-hotpot", "still", "px_hotpot", "全聯火鍋祭"),
    (r"食品_\IMG_6911.jpg", "x-centrum", "still", "centrum", "善存｜全家人"),
    (r"民生用品_\IMG_6910.jpg", "x-rinnai", "still", "rinnai", "林內 熱水器"),
    (r"民生用品_\IMG_9029.jpeg", "x-rtmart", "still", "rtmart", "寶家 開幕平面"),
    (r"政府_\IMG_5987.jpg", "x-gov-1", "still", None, "形象片劇照"),
    (r"政府_\IMG_5989.jpg", "x-gov-2", "still", None, "形象片劇照"),
    (r"政府_\IMG_5998.jpg", "x-gov-3", "still", None, "形象片劇照"),
    (r"律動_\197217181_1596049754064055_2106364443265257378_n.png", "x-blouse", "still", None, "形象片劇照"),
    (r"保養品_\img_3943__2.jpg", "x-serum-1", "still", None, "保養品｜平面"),
    (r"保養品_\img_3945__2.jpg", "x-serum-2", "still", None, "保養品｜平面"),
    (r"保養品_\img_6346E.jpg", "x-splash", "still", None, "洗面乳｜潑水"),
    (r"保養品_\img_6345E.jpg", "x-mirror", "still", None, "洗面乳｜鏡前"),
    (r"保養品_\img_6348E.jpg", "x-pore", "still", None, "洗面乳｜特寫"),
    (r"保養品_\img_6350E.jpg", "x-tube", "still", None, "洗面乳｜產品"),
    (r"台灣戲劇_\IMG_3900.PNG", "x-drama-1", "still", "dadai", "民視八點檔《大時代》"),
    (r"台灣戲劇_\IMG_3902.PNG", "x-drama-2", "still", "dadai", "民視八點檔《大時代》"),
    (r"試鏡照_\戲名：葉小姐.jpg", "x-queen", "still", "queen", "Netflix《影后》葉小姐"),

    # ---------------------------------------------------------------- work (work page only)
    (r"補充修改需求\S__124928302_0.jpg", "w-pome", "work", "pome", "Panasonic PoME｜鏡週刊報導"),
    (r"補充修改需求\S__124928299_0.jpg", "w-taiyen", "work", "taiyen", "台鹽生技｜平面"),
    (r"補充修改需求\S__124928301_0.jpg", "w-smarter", "work", "smarter", "SPA 減壓按摩課程｜平面"),
    (r"補充修改需求\S__124928297_0.jpg", "w-eva-ig", "work", "eva_usa", "長榮航空｜官方 Instagram"),
    (r"補充修改需求\S__124928298_0.jpg", "w-eva-web", "work", "eva_usa", "長榮航空｜官方網站"),
]

# Hand-checked overrides, all in percent of the SOURCE image (before CROP).
# PATCH  inpaint boxes over player UI left in phone captures (volume icon).
# CROP   (left, top, right, bottom) to drop letterbox bars, progress bars, IG hearts.
# FOCUS  (x, y) of the artist's face or hands; wins over the Haar guess.
PATCH = {
    "h-lbion": [(88, 78, 98, 95)],
    "h-nivea": [(89, 91.5, 98, 99)],
}

CROP = {
    "x-drama-1": (9.0, 0, 87.5, 92.5),
    "x-drama-2": (9.0, 0, 87.5, 95.0),
    "x-gov-1": (0, 0, 100, 89),
    "x-gov-2": (0, 0, 100, 89),
    "x-gov-3": (0, 0, 100, 89),
    "w-eva-ig": (0, 31.7, 100, 61.9),
    "w-eva-web": (0, 7.2, 100, 59),
}

FOCUS = {
    "p-rouge-1": (48, 20),
    "st-crown-2": (46, 30),
    "c-poster": (56, 25),
    "h-clorox": (55, 40),
    "h-bosch-1": (15, 55),
    "h-711-tea-1": (60, 35),
    "x-drama-1": (69, 38),
    "x-drama-2": (54, 40),
    "x-gov-1": (22, 45),
    "x-gov-2": (46, 55),
    "x-gov-3": (22, 55),
    "w-pome": (72, 25),
    "w-taiyen": (60, 45),
    "w-smarter": (49, 40),
}
