"""Hand-curated catalog of Shiny Chiu's works.

Sources: two DOCX profiles, the 2026.11.18 PPT, the 2026.11.18 showreel PDF,
both YouTube playlists and the local media folders. Every role tag needs
evidence (title, document, folder name or a verified frame).

Fields
  key    unique slug, also the media file prefix
  brand  brand / artist shown as the card title
  title  spot name
  year   PDF/PPT year first, otherwise the official upload year; None = not
         sourced (build_data fills it from the YouTube upload date when it can)
  types  tvc film hand print mv drama
  ind    industry key (see IND)
  roles  role keys (see ROLES)
  yt     YouTube id of the best public cut
  t      start second for the embed (where she appears / speaks)
  src    glob of the local file, relative to SRC_ROOT, for the hover loop
  clip   optional (start, seconds) override for the highlight loop (5 s at most)
  cover  poster override: a time in seconds, (t, left, top, right, bottom) with a
         crop in percent of the frame, or an image slug from images.py
  preview False = poster only, no loop (the clip would show someone else)
  celeb  the star whose hands she doubled
  cast   co-star / spokesperson in the same spot
  alt    list of (label, url) when the work lives outside YouTube
  more   list of (label, youtube id) extra cuts or behind the scenes
  note   short visible note
  feat   rank in the featured strip (0 = not featured)
  live   False when the work has no public video (text-only catalog row)
"""

import os

# Raw material folder (not in the repo). Set SHINY_SRC_ROOT to point build_media.py at your own copy.
SRC_ROOT = os.environ.get("SHINY_SRC_ROOT", r"F:\Downloads\個人形象網站")

TYPES = {
    "tvc": "電視廣告",
    "film": "形象片・微電影",
    "hand": "手部模特兒",
    "print": "平面攝影",
    "mv": "音樂 MV",
    "drama": "戲劇影集",
}

IND = {
    "food": "食品飲料",
    "health": "保健醫藥",
    "beauty": "美妝保養",
    "home": "居家家電",
    "fashion": "服飾精品",
    "tech": "科技通訊",
    "estate": "地產金融",
    "public": "政府公益",
    "travel": "觀光交通",
    "retail": "通路服務",
    "ent": "娛樂文教",
    "event": "運動賽事",
}

ROLES = {
    "mom": "人妻・媽媽",
    "ol": "都會知性",
    "pro": "專業人士",
    "sport": "運動律動",
    "period": "古裝",
    "special": "特殊造型",
}

WORKS = []


def W(key, brand, title, year, types, ind, roles="", yt=None, t=0, src=None, clip=None,
      celeb=None, cast=None, alt=(), more=(), note=None, feat=0, live=None, check=None,
      cover=None, preview=True):
    # note: shown on the site; check: internal question for the artist, never published
    WORKS.append({
        "key": key, "brand": brand, "title": title, "year": year,
        "types": types.split(), "ind": ind, "roles": roles.split(),
        "yt": yt, "t": t, "src": src, "clip": clip, "cover": cover, "preview": preview, "celeb": celeb, "cast": cast,
        "alt": list(alt), "more": list(more), "note": note, "check": check, "feat": feat,
        "live": bool(yt or src or alt) if live is None else live,
    })


# ---------------------------------------------------------------- 2026
W("cht", "中華電信", "HiNet 光世代｜給我一個穩 讓愛更靠近", 2026, "tvc", "tech", "mom",
  yt="nnHne4XmPgc", t=9, feat=1, note="0:09 起人妻角色")
W("niangjia", "娘家", "舒芙淨私密益生菌", 2026, "tvc", "health",
  yt="Dp6QrZW7rtk", src=r"食品_\娘家*.mp4")
W("nivea26", "妮維雅", "630 肌光水乳", 2026, "hand", "beauty", celeb="郭雪芙",
  yt="RUi8jXOpJu4")  # no loop: her face is in every frame
W("mandarin", "文華東方酒店", "品牌形象", 2026, "film", "travel")
W("zhaopu", "兆璞建設", "品牌形象", 2026, "film", "estate")
W("hsbc", "匯豐銀行", "品牌形象", 2026, "film", "estate")
W("yungda", "永達建設", "暈炭篇", 2026, "film", "estate")
W("sampo_mw", "SAMPO 聲寶", "蒸烘烤微波爐", 2026, "hand", "home", yt="h00QmNbBbXE")
W("toshiba", "Toshiba", "T35 洗衣機", 2026, "hand", "home")
W("amway_pot", "安麗", "鍋具", 2026, "hand", "home", yt="zHUUt_CpuLg",
  more=[("30 公分燉炒鍋 使用與養護", "bMoXfzosQJs")])
W("pengyuan", "彭園餐廳", "年菜", 2026, "hand", "food",
  alt=[("Instagram Reels", "https://www.instagram.com/reel/De_U_f6AFxa/")])
W("aquapure", "AQUA-PURE", "熱飲機", 2026, "hand", "home")

# ---------------------------------------------------------------- 2025
W("eva_skyshop", "長榮航空 EVA AIR", "Sky Shop 免稅品｜女主角", 2025, "tvc", "travel", "ol",
  yt="MOFw-wLb2bU", src=r"知性女_\20241230長榮免稅*.mp4", feat=2)
W("px_hotpot", "全聯福利中心", "2025 火鍋祭｜持續降雨篇", 2025, "tvc", "retail",
  yt="UEKz8AOHKnM", src=r"食品_\2025 全聯火鍋祭*.mp4", feat=8)
W("rinnai", "日本林內 Rinnai", "真適溫晶片熱水器", 2025, "tvc hand", "home",
  yt="luBEQ3en_Jw", src=r"民生用品_\Rinnai*.mp4")
W("centrum", "善存", "益生菌｜媽媽", 2025, "tvc", "health", "mom", yt="tumslzwrfXY")
W("cpa", "會計師公會", "形象片", 2025, "film", "estate")
W("qiaohu", "巧連智", "巧虎媽", 2025, "tvc", "ent", "mom", yt="nFjAyseRQSk", feat=5)
W("otrivin", "歐治鼻 Otrivin", "關鍵時刻鼻塞救場", 2025, "tvc", "health", yt="FeXNSKd-QGg")
W("ndc", "國發會", "創業計畫", 2025, "film", "public", yt="Q89Jva5qca4")
W("lbion", "Lbion", "日本化妝水", 2025, "hand", "beauty", yt="uPbSyHowa6k")
W("oneboy", "ONE BOY", "冰鋒衣 6.0", 2025, "hand", "fashion", celeb="郭雪芙",
  yt="JkCbIGS1hH8", feat=13,
  alt=[("雲端影片", "https://drive.google.com/file/d/1MW4Q5PzorkiB_QC1_d3RQoEZceH7gPen/view")])
W("idio", "IDIO", "橙纖凍", 2025, "hand", "health", celeb="安心亞",
  yt="JLnJrPMguic", more=[("廣告編舞版", "R2qAwnu1EVk")],
  preview=False, cover=(6.6, 52, 58, 100, 100))  # thumb holding the sachet, no face
W("funai", "船井生醫", "burner 極纖錠", 2025, "hand", "health", celeb="林心如",
  yt="iO2LsUuvrZE", feat=10)
W("chazidang", "茶籽堂", "商品平面・動態", 2025, "hand print", "beauty", note="後製中")
W("sampo_oven", "SAMPO 聲寶", "隱藏發熱管電烤箱", 2025, "hand", "home", yt="bYDQbtc3pT4")

# ---------------------------------------------------------------- 2024
W("jusheng", "鉅陞建築", "國民老公溫昇豪｜一日人妻", 2024, "film", "estate", "mom",
  yt="HnGQ5ZimVSE", src=r"建案_\2025【國民老公*.mp4", cast="溫昇豪")
W("metro_jieke", "台北捷運", "形象影片｜捷客篇", 2024, "film", "travel", "mom",
  yt="iEXF9aBGqSc", t=22, src=r"政府_\台北捷運形象影片*.mp4", note="0:22 家庭組")
W("unitedway", "聯合勸募", "一日捐｜尋找公益標準答案", 2024, "film", "public",
  yt="5wAQ1zm_C1g", cast="陳柏霖")
W("seirogan", "日本大幸正露丸", "正露丸＋糖衣錠 CM", 2024, "tvc print", "health",
  yt="yzcznPLXe0Q", src=r"食品_\大幸正露丸*.mp4")
W("heran", "禾聯電器", "品牌形象", 2024, "film", "home")
W("sks", "中興保全", "科技開創者｜未來篇", 2024, "film", "tech", yt="COAgTCuPdIM")
W("biore_water", "蜜妮 Bioré", "水狀防曬乳｜動態＋平面", 2024, "tvc hand print", "beauty",
  alt=[("雲端影片", "https://drive.google.com/file/d/1xk28us1_fxq93-yxLglrqeoJMo1GkYqP/view")])
W("irent", "iRent 和雲", "企業形象＋IG 生活", 2024, "film print", "travel",
  alt=[("Instagram", "https://www.instagram.com/p/C4kTk6FLkRE/")])
W("dv", "DV 麗彤生醫", "醇享受機能飲", 2024, "tvc", "health", cast="張榕容",
  yt="vWNK51b0Y7A", src=r"食品_\【DV麗彤生醫】*.mp4")
W("foodpanda_ty", "foodpanda", "企業感謝片", 2024, "film", "retail")
W("safeware", "賽威科 Safeware", "系統形象", 2024, "film", "tech")
W("citycafe_jw", "7-ELEVEN CITY PRIMA", "Johnnie Walker 咖啡", 2024, "hand print", "food")
W("loreal", "巴黎萊雅 L'Oréal", "紫熨斗 PRO", 2024, "hand", "beauty", celeb="楊謹華",
  yt="IisMKNYxnv8")
W("ty_women", "桃園市政府婦幼發展局", "婦幼政策宣傳", 2024, "film", "public",
  yt="JB9Nvzp6Ck8", src=r"政府_\桃園市政府婦幼*.mp4")
W("ty_lotus", "桃園蓮花季", "2024 30 秒 CF", 2024, "tvc", "travel", yt="818WJ1CjFtw")
W("jinguashi", "金瓜石", "20 周年｜探索黃金山城", 2024, "film", "travel",
  yt="YNRxGZ6ZydQ", src=r"觀光_\金瓜石*.mp4")
W("hualien", "花蓮縣環保局", "探索花蓮的永續生活", 2024, "film", "travel",
  yt="FXEweAD_rtQ", src=r"觀光_\*花蓮*.mp4")
W("yungshin", "永信藥品", "時刻在乎篇", 2024, "tvc", "health", yt="zvY-AK8UwBo")
W("homedesyne", "捷安傢飾", "冷氣片簾", 2024, "tvc", "home",
  yt="PWSy4rqKqJI", src=r"民生用品_\隔冷氣*.mp4")
W("smarter", "詩嫚特", "超能淨顏洗卸凝露", 2024, "tvc print", "beauty", yt="zbK_38jW2-0")
W("chaoyang", "朝陽富元教育", "如何給孩子最好的", 2024, "film", "ent", yt="tLiIWlgxg4E")

# ---------------------------------------------------------------- 2023
W("tourism_th", "交通部觀光署", "泰國市場宣傳｜生活篇", 2023, "film", "travel",
  src=r"觀光_\Taiwan Tourism*.mp4",
  alt=[("Instagram", "https://www.instagram.com/p/Cx3CJXzxv2o/")],
  note="YouTube 版限地區播放")
W("happygo", "HAPPY GO", "地球母親日｜母親節篇", 2023, "film", "retail", "mom", yt="3XBxL0UyoRw")
W("derek", "Derek 德瑞克名床", "動態＋平面", 2023, "tvc print", "home",
  alt=[("Facebook 平面", "https://www.facebook.com/photo/?fbid=355608966792691&set=a.317285923958329")])
W("benq_tv", "BenQ", "電視｜彩色管理實驗室", 2023, "tvc", "tech")
W("lienshuo", "聯碩冷氣", "汰舊換新篇", 2023, "tvc", "home",
  yt="TrfAXS-SXD8", more=[("節能補助篇", "netplLIOAhw")])
W("skoda", "Škoda", "德國汽車", 2023, "tvc", "travel", note="原影片已下架")
W("mpb", "交通部航務局", "海外打工詐騙宣導片", 2023, "film", "public")
W("lima", "LiMA 原民商店", "品牌形象", 2023, "film", "retail", yt="GyAsziWqMLc")
W("twfin", "台灣理財通", "品牌形象", 2023, "film", "estate")
W("wuming", "無名江湖", "古裝遊戲", 2023, "tvc", "ent", "period",
  yt="bXuWQt1dgoM", src=r"人妻_\無名江湖*.mp4")
W("farglory", "興富發建設", "品牌 MV", 2023, "film", "estate",
  src=r"建案_\20230413興富發MV.mp4", note="未找到公開連結，僅留精華片段")
W("huanhuan", "桓桓溫州建案", "動態＋平面週刊", 2023, "film print", "estate")
W("judicial", "司法院", "司法改革｜勞動事件篇", 2023, "tvc", "public", "mom",
  yt="L5Z7iqL2zjQ", t=7, src=r"政府_\司法改革*.mp4", feat=9, note="0:07 起人妻台詞")
W("huggies", "好奇 Huggies", "小森林紙尿褲｜零著感體驗", 2023, "hand", "home",
  yt="kZsO5aVfoPk", feat=12)
W("biore_spray", "Bioré", "含水防曬水珠噴霧", 2023, "hand", "beauty", celeb="溫貞菱",
  yt="TR1Okb5SCI0")
W("zhang", "南僑 樟之物語", "洗對臉 聽好歌", 2023, "hand", "beauty", celeb="李翊君",
  yt="i4wUwhJ9mjs")
W("jueshi", "冠軍國際生醫", "絕世好凍", 2023, "hand", "health", celeb="邵雨薇",
  live=True, preview=False, cover=9.0)  # artist: still only (hand on the turntable), no video link
W("skii", "SK-II", "青春露・活膚霜", 2023, "hand", "beauty", celeb="吳速玲",
  alt=[("Instagram", "https://www.instagram.com/reel/Cwpjq-Uvd7Y/")])
W("linfengying", "林鳳營", "美好生活，好好感受濃純香", 2023, "hand", "food", celeb="楊謹華",
  yt="pHhXVrCfJY0", feat=11)
W("uber", "Uber Taxi", "千手觀音篇", 2023, "hand", "travel")
W("yishiling", "一匙靈", "洗衣精", 2023, "hand", "home", celeb="Ella", note="官方影片未公開")
W("drwu", "Dr. Wu", "杏仁酸精華液", 2023, "hand", "beauty", celeb="Ella")
W("bessie", "BESSIE Lady", "鉑金燕窩膠原蛋", 2023, "hand", "health", celeb="Ella",
  alt=[("Facebook 影片", "https://www.facebook.com/watch/?v=1504759770284363")])
W("acer", "Acer", "Aspire Vero 環保筆電", 2023, "hand", "tech", yt="FdKp_O6Wp8w")
W("omnia", "倍加能 Omnia", "MagSafe 車用無線充電器", 2023, "hand", "tech", yt="gsMHQYmwJJA")
W("ozio", "final OZIO", "年代保養篇", 2023, "tvc", "beauty",
  yt="cQ_6Bry5hfU", more=[("時間停止篇", "jJUn3alhjCU")])
W("shengli", "生麗國際", "保養品系列｜明星商品篇", 2023, "tvc", "beauty",
  yt="gqAf309eJzc", src=r"保養品_\【生麗國際】*.mp4")
W("ntpc", "新北市社會局", "公益形象", 2023, "film", "public", yt="kJohyQAFGMg")
W("tfc", "TFC 臺北婦產科", "創造生命，讓愛延續", 2023, "film", "health", yt="ru8uSEWOAoU")
W("compeed", "康威多", "愛膚人工皮｜全家大小篇", 2023, "tvc", "health", "mom", yt="oe2r6mb21QU")

# ---------------------------------------------------------------- 2022
W("uniqlo", "UNIQLO", "AIRism 科技空氣衣｜知性都市・北部篇", 2022, "tvc", "fashion", "ol",
  yt="RjpP7y0CH5Q", src=r"知性女_\*AIRism*.mp4", feat=4)
W("taiyen", "台鹽", "海洋鹼性離子水｜動態＋平面", 2022, "tvc print", "food", yt="24UGwVCajyc",
  cover=31.5)  # blue tank top
W("movefree", "Move Free 益節", "薑黃＋羅望精萃｜登山篇", 2022, "tvc", "health", "sport",
  yt="VOKxgu1CjyQ", src=r"食品_\持續運動不受限*.mp4", feat=3)
W("metro_fresh", "台北捷運 × 欣興電子", "Metro Fresh 植物工廠", 2022, "film", "travel",
  yt="JSndXP39sXE", src=r"政府_\台北捷運Metro Taipei_Metro Fresh*.mp4")
W("pome", "Panasonic 國際牌", "PoME 概念體驗館形象", 2022, "film print", "home", "ol",
  yt="JB2MydkMvfE", src=r"知性女_\Panasonic*.mp4", cover="w-pome",
  alt=[("鏡週刊報導", "https://www.mirrormedia.mg/story/20220517corpmkt001")])
W("weider", "WEIDER 威德", "益生菌｜唱跳篇", 2022, "tvc", "health", "sport",
  yt="rA9QZpS0BlI", src=r"律動_\WEIDER*.mp4", cover=26.0)  # dancing in the centre
W("px_bread", "全聯福利中心", "READ BREAD｜閱讀篇", 2022, "tvc", "retail",
  yt="VixTrxFX3T4", src=r"食品_\【2022 全聯*.mp4", cover=6.0)
W("yehliu", "野柳", "觀光宣傳", 2022, "film", "travel")
W("aov", "Garena 傳說對決", "農曆新年形象｜新年有你", 2022, "tvc", "ent",
  yt="uEW2DhMwSvo", src=r"遊戲_\*傳說對決*.mp4")
W("bigcity", "新竹大遠百", "開幕形象", 2022, "film", "retail")
W("quaker_oat", "桂格", "燕麥飲", 2022, "tvc hand", "food",
  alt=[("雲端素材", "https://drive.google.com/drive/folders/1-Cwml9Q0neH81YrLG2hHstqr6o11EwO9")])
W("lp33", "LP33", "優酪乳", 2022, "tvc", "health")
W("deyi", "得意的一天", "高油酸葵花油", 2022, "tvc", "food",
  yt="wo_djK8X1QQ", src=r"食品_\得意的一天*.mp4")
W("benq_trevolo", "BenQ", "treVolo U 語言學習喇叭", 2022, "tvc", "tech", yt="6hNktNXmhmY")
W("fujia", "富佳生技", "艾卡爾家用檢測｜形象影片", 2022, "film", "health", yt="EaXRDlcfGm8")
W("dennai", "德恩奈", "大口享樂篇", 2022, "tvc", "health", yt="IQHTlqxOPK4")
W("qgas", "Q.GAS", "家庭篇", 2022, "tvc", "home", "mom", yt="dzZwl3fPF0Q")
W("ohtrust", "歐舒特", "全淨防護每一刻", 2022, "tvc", "home",
  yt="RjH-PS-chdI", src=r"民生用品_\噗咻*.mp4")
W("tiandi", "桂格", "天地合補｜一起篇", 2022, "tvc", "health", yt="AFYeX4sPx8E")
W("meiji", "明治 meiji", "巧克力｜治造美好篇", 2022, "hand", "food", yt="cYMRHYKxQGE")
W("px_stamp", "全聯福利中心", "全店印花｜德國雙人重磅回歸", 2022, "hand", "retail", yt="M-vU_co7jCU")
W("brands_xb", "統一", "心焙雞精｜用心上市篇", 2022, "hand", "health", yt="RnxS5qEb2zg")
W("clorox", "高樂氏", "清潔劑｜動態＋平面", 2022, "hand print", "home",
  alt=[("Facebook 影片", "https://fb.watch/nYf-ICa1Iu/"),
       ("Facebook 平面", "https://www.facebook.com/749626508475209/photos/a.749628255141701/5327038437400637/")])
W("xiliaoba", "喜療疤", "修復軟膏｜手模＋平面", 2022, "hand print", "health",
  alt=[("Facebook", "https://www.facebook.com/christina.chiu.7/posts/10160305629066332")])
W("suntory", "三得利 蜜得絲", "洗面乳平面（香港）", 2022, "print hand", "beauty")
W("aroma", "Aroma Housewares", "電子鍋", 2022, "hand", "home", yt="q56UQEwXndM")

# ---------------------------------------------------------------- 2021
W("anbu", "新安琪兒", "安哺 3｜媽媽篇", 2021, "tvc", "food", "mom",
  yt="VvZI27lGUFg", src=r"食品_\【安哺3】*.mp4")
W("philips", "飛利浦", "牙刷選擇篇｜人妻", 2021, "tvc", "home", "mom", yt="2ZxmF7CJTZ4",
  preview=False, cover=(60.6, 58, 15, 90, 85))  # her face only: the male lead has an exclusive contract
W("bedworld", "床的世界", "年終慶｜楓葉篇", 2021, "tvc print", "home", yt="9oG4w0Zkn4Q",
  note="另有 2021 冬季、2022 秋季檔期")
W("coke", "可口可樂", "TVC", 2021, "tvc", "food")
W("carrefour", "家樂福", "萌萌家樂福｜新年快樂守則", 2021, "tvc", "retail",
  src=r"食品_\《萌萌家樂福》*.mp4", note="官方連結已設為私人，僅留精華片段")
W("uni_duoduo", "統一多多", "TVC", 2021, "tvc", "food", note="官方影片未公開")
W("snowbrand", "雪印", "兒童奶粉", 2021, "tvc", "food")
W("kige", "起家 KIGE", "床墊形象廣告｜媽媽", 2021, "film", "home", "mom",
  yt="hSd9C-iovwg", src=r"建案_\*起家KIGE*.mp4", cover=70.2)  # her face only
W("inada", "稻田 INADA", "按摩椅｜人妻的嘮叨篇", 2021, "tvc", "home", "mom", yt="tcrlV6qIN0Q")
W("miaoershu", "妙而舒", "日本肌研究｜柔軟超能力研究員", 2021, "tvc", "home", "pro",
  yt="Omkfj15GP9Q", src=r"知性女_\妙而舒*.mp4")
W("sinyi", "信義房屋", "我的超人斗篷", 2021, "film", "estate", "mom",
  yt="NyvSoCpVDMQ", src=r"人妻_\【信義房屋】*.mp4")
W("moi_rent", "內政部", "公益出租人謝謝你篇", 2021, "film", "public", "mom", yt="tJNqD5UaKC4",
  cover=21.5)  # she plays the mother only
W("judge", "司法院", "國民法官｜吳念真牛奶篇", 2021, "film", "public", yt="js6r1l0strM")
W("huayang", "花漾萬金", "品蟹泡湯賞杜鵑", 2021, "film", "travel", yt="sjeHxXoR56g")
W("drcare", "Dr.CARE 凱兒", "因為在乎，所以守護", 2021, "hand", "beauty", 
  yt="xkwEMPTTj7o", more=[("CF 花絮", "bcvupc9S6gg")])
W("joyoung", "九陽 Joyoung", "LINE FRIENDS 萌廚報到", 2021, "hand", "home", yt="5c3XMcN3BGk")
W("buffalo", "牛頭牌", "全智能原味鍋", 2021, "hand", "home", yt="AvIvSK9OUpU")
W("darlie", "黑人牙膏", "高酵亮白｜TVC＋平面", 2021, "hand print", "home", yt="eyQc0ssDjqk",
  alt=[("Facebook 平面", "https://fb.watch/9G2AvbTE74/")])
W("ferri", "斐儷珠寶 Ferri", "手模", 2021, "hand", "fashion", yt="mxtF2QlkQTs")
W("nivea21", "妮維雅", "乳液", 2021, "hand", "beauty",
  alt=[("Facebook 影片", "https://fb.watch/9SHa3aAqwa/")])
W("citycafe_tea", "CITY CAFE", "現萃茶", 2021, "hand", "food",
  alt=[("Facebook", "https://www.facebook.com/103916741761687/posts/272676568219036/")])
W("bosch", "BOSCH", "洗碗機", 2021, "hand", "home",
  alt=[("品牌網頁", "https://www.bosch-home.com.tw/specials/90days")])
W("fuji", "FUJI 按摩椅", "愛沙發｜飛機篇", 2021, "hand", "home", celeb="林依晨", yt="2KDjgGrWsHQ",
  preview=False, cover=(12.6, 18, 22, 82, 100))  # the see-through hands are hers
W("cleverin", "加護靈 cleverin", "24 小時主動式空間抑菌｜廁所篇", 2021, "tvc", "home",
  yt="J4HQKYI25uA", src=r"民生用品_\加護靈*.mp4")
W("omron", "歐姆龍 OMRON", "藍牙血壓計｜血壓報報篇", 2021, "tvc", "health",
  yt="2gYfTS0WSDs", src=r"民生用品_\歐姆龍*.mp4")
W("carrefour_hand", "家樂福", "手模", 2021, "hand", "retail", note="官方影片未公開")
W("meiji21", "明治 meiji", "巧克力", 2021, "hand", "food", note="官方影片未公開")

# ---------------------------------------------------------------- 2020
W("hot", "HOT 大聯盟", "租車網｜人妻角色", 2020, "tvc", "travel", "mom",
  yt="JoefTjMSYIQ", src=r"民生用品_\【2020年春來乍到*.mp4", feat=6,
  more=[("官方頻道版", "80-cRBFFcUo")])
W("fresh", "福樂", "頂級希臘式無加糖優酪", 2020, "tvc", "food",
  yt="DxOCGSoLqZs", src=r"食品_\福樂頂級希臘式*.mp4")
W("googlemini", "Google Nest Mini", "智慧家電｜雙人瑜珈篇", 2020, "tvc", "tech", "sport",
  yt="MxsECIEyzuk", feat=7)
W("shenpu", "深浦", "養肝丸", 2020, "tvc", "health",
  yt="ude87NnEJE0", src=r"食品_\深浦養肝丸*.mp4")
W("sienta", "TOYOTA SIENTA", "CROSSOVER 電影預告", 2020, "tvc", "travel", "special",
  src=r"特殊造型_\SIENTA*.mp4", more=[("拍攝花絮", "23bh4QGQzRw")])
W("aijiang", "珍好饌", "愛醬｜露營篇", 2020, "tvc", "food", note="YouTube 版限地區播放")
W("kirin", "KIRIN 午後の紅茶", "無糖紅茶", 2020, "hand", "food", yt="2EwZ5n8AcRw")
W("kangshifu", "康師傅", "手擀麵", 2020, "hand", "food",
  alt=[("Vimeo", "https://vimeo.com/414831723")])
W("kebu", "克補", "B 群", 2020, "hand", "health")
W("media_eq", "media 媚點", "高 EQ 篇", 2020, "hand", "beauty", celeb="Selina", note="原影片已下架")
W("amway_bruno", "安麗 Amway", "All Day 優蛋白 × BRUNO", 2020, "hand", "home", yt="JERXCSsqJ8E")
W("philips_pot", "飛利浦", "智慧萬用鍋", 2020, "hand", "home", yt="U0omIQkHVPo")
W("brands_clam", "白蘭氏", "蜆精", 2020, "tvc", "health", yt="JAhAV8-OxHg")
W("anxin", "安信建經", "2020 品牌形象", 2020, "film", "estate", yt="PWkCRRKut2E")
W("marathon", "臺北馬拉松", "2020 TAIPEI MARATHON", 2020, "film", "event", "sport", yt="LIKL2FHlE_U")
W("selfdrive", "臺灣自駕挑戰賽", "自駕車幸福接駁篇", 2020, "film", "tech", yt="CwFCnL9LXF8")
W("bodyshop", "THE BODY SHOP × 勵馨", "Speak up! 勇敢說出來", 2020, "film", "public", yt="S-L5hNWm9vg")
W("chiayi", "嘉義市文化局", "管樂搖滾 BAR｜振奮篇", 2020, "film", "public", yt="C-hA826WPK8")
W("taopan", "陶板屋", "18 週年｜家・溫度 第三篇《這一天》", 2020, "film", "food",
  yt="JhAs0MiWZ6Q", src=r"食品_\18週年慶*.mp4")
W("tianjiao", "三立台劇《天之嬌女》", "劇中演出", 2020, "drama", "ent", yt="gsH_toIX9P4")

# ---------------------------------------------------------------- 2019
W("eva_usa", "長榮航空 EVA AIR USA", "Birthday", 2019, "tvc", "travel",
  yt="hCptcRlMKDo", src=r"知性女_\USA長榮航空Birthday.mp4",
  preview=False, cover=29.0)  # artist: no uniform on covers
W("neulive", "紐力活", "葡萄糖胺形象篇", 2019, "tvc", "health", yt="Rfx-Cc3StFg")
W("trplus", "特力屋", "66 好宅節｜LED 燈具篇", 2019, "tvc", "home", "sport",
  yt="c67KvSUedFs", src=r"律動_\H. 特力屋*.mp4")
W("penghu", "農漁局 澎湖觀光", "優鮮標章", 2019, "film", "travel", yt="i252HlgliPw")
W("daiyu", "大裕 三支雨傘標", "消炎止痛錠", 2019, "tvc", "health", yt="-64SEZw8S0A",
  check="PPT 記為「友露安 消炎止痛」")
W("kuangchuan", "光泉", "調味乳｜家的滋味", 2019, "tvc", "food", yt="y2SXFPPFPbo")
W("weidale", "鄭杏泰 胃達樂", "胃什麼篇", 2019, "tvc", "health", yt="k94SHG8ABk4")
W("utrust", "有巢氏房屋", "2019 電視廣告", 2019, "tvc", "estate", yt="m_oX3vKlN-k")
W("coco", "CoCo 都可", "搖滾生日趴｜滿足渴望篇", 2019, "tvc", "food", yt="uZmsD0cVYSs")
W("neuter", "動物保護資訊網", "要絕育｜毛孩不能亂亂篇", 2019, "film", "public", yt="G2sUibET5bs")
W("ohta", "太田水素工坊", "品牌形象", 2019, "tvc", "health", yt="5XhxyFalYak")
W("chagall", "名軒建設", "夏卡爾｜三代同鄰", 2019, "film", "estate",
  yt="yL4OVdk_4Jk", src=r"建案_\一層兩戶*.mp4")
W("mymusic", "MyMusic × Google Nest Mini", "音樂聲控即播", 2019, "tvc", "tech", "sport",
  yt="MIxdjILvdWw", src=r"律動_\【完整版】MyMusic*.mp4")
W("esteelauder", "雅詩蘭黛", "小棕瓶｜The night is yours", 2019, "hand", "beauty", celeb="Ella",
  yt="hEU0VDliqYg", src=r"手模_\The night is yours*.mp4")
W("katina", "卡迪那", "全天然洋芋片｜天然美味篇", 2019, "hand", "food",
  yt="K-lkEPdwXd8", src=r"手模_\卡迪那*.mp4")
W("media_petal", "media 媚點", "粉嫩保濕礦物粉底霜｜質地篇", 2019, "hand", "beauty", celeb="Selina",
  src=r"手模_\media 媚點*.mp4", note="官方連結已下架，僅留精華片段")
W("brands_chicken", "白蘭氏", "雞精平面", 2019, "print hand", "health")
W("twbeer", "台灣啤酒", "手模", 2019, "hand", "food", celeb="林依晨")
W("carrefour_pot", "家樂福", "鍋具", 2019, "hand", "retail", note="官方影片未公開")

# ---------------------------------------------------------------- 2018 and earlier
W("quaker_ginseng", "桂格", "養氣人蔘禮盒｜中秋篇", 2018, "tvc", "health")
W("lpga", "裙襬搖搖 LPGA", "2018 台灣錦標賽官方廣告", 2018, "tvc", "event", "sport",
  yt="J4VSHO-58tc", src=r"律動_\H. 裙襬搖搖*.mp4")
W("linetoday", "LINE TODAY", "向右一點 精彩多一點｜辦公室篇", 2018, "tvc", "tech", "ol",
  yt="MguBvlnP5Lw", src=r"知性女_\H.【LINE TODAY】*.mp4")
W("kiwi", "紐西蘭奇異果", "TVC", 2018, "tvc", "food")
W("wra", "經濟部水利署", "前瞻水環境建設｜未來篇", 2018, "film", "public", yt="A9HonDt2dnA")
W("biore_cleanse", "Bioré 卸粧", "溫感淨透卸粧精華乳", 2017, "hand", "beauty", celeb="孟耿如",
  yt="QMjlPk2oSvQ")  # no loop: no shot without her face
W("metro_culture", "台北捷運", "文化節｜關懷禮讓篇", 2016, "film", "travel", yt="vsKgTCqPXeE",
  check="PDF 記為 2017")
W("cpc", "台灣中油", "微電影", 2016, "film", "public")
W("wegirls", "WE GIRLS 薇格美學", "讓美麗繼續深造", 2015, "tvc", "beauty",
  yt="uBPSR_UTT70", src=r"保養品_\H. 薇格美學*.mp4")
W("energy", "經濟部能源署", "能源選擇｜工作團隊面試甄選篇", 2015, "film", "public", yt="u4mnBj3VPZM")
W("pizzahut", "必勝客", "皇家起司七重奏", 2014, "tvc", "food", yt="XqiHKwyaNTA")

# ---------------------------------------------------------------- drama
W("queen", "Netflix《影后》", "第一集｜飾 葉小姐", 2024, "drama", "ent")
W("hkfilm", "港片《真相禁區》", "飾 女警", 2016, "drama", "ent", "pro")
W("dadai", "民視八點檔《大時代》", "劇中演出", None, "drama", "ent", "ol",
  check="年份待藝人確認")

# ---------------------------------------------------------------- music video
MV = r"MV_\MV"
W("mv_michael", "光良", "那些愛過的事", 2015, "mv", "ent", yt="nRpyf28NRGo",
  src=MV + r"\光良*官方 Official 完整版 MV.mp4", more=[("MV 花絮", "tGdvPhYMpQU")], feat=15)
W("mv_joi", "蔡淳佳", "我是我", 2017, "mv", "ent", yt="Dxh4edMWXKk", src=MV + r"\蔡淳佳*.mp4")
W("mv_amber", "安心亞", "別再撐了", 2016, "mv", "ent", live=False)  # artist: text only
W("mv_vision", "魏晨", "Where Went Yesterday", 2016, "mv", "ent", live=False)  # artist: text only
W("mv_rainie", "楊丞琳", "失憶的金魚", 2014, "mv", "ent", yt="kn6_RH1t7_I", src=MV + r"\楊丞琳*.mp4")
W("mv_aya", "柳翰雅", "火鍋爽", 2014, "mv", "ent", yt="aV8vSA3nEJM", src=MV + r"\柳翰雅*.mp4")
W("mv_alex", "李韋", "我說", 2014, "mv", "ent", yt="2txEJ97_iRc", src=MV + r"\李韋*.mp4")
W("mv_yangzhe", "楊哲", "阿郎行船曲｜三立《世間情》主題曲", 2014, "mv", "ent", yt="HX96xQG9k7Q",
  src=MV + r"\*楊哲*.mp4")
W("mv_jj", "林俊傑", "黑暗騎士｜黑蝕微電影 上集", 2013, "mv", "ent", yt="vagZz-967HU",
  src=MV + r"\林俊傑*.mp4")
W("mv_chen", "陳隨意", "牡丹雨（台語）", 2015, "mv", "ent")

# ---------------------------------------------------------------- print (平面)
P = "print"
W("isabel", "Isabel Marant", "法國服飾品牌", 2024, P, "fashion",
  alt=[("Instagram", "https://www.instagram.com/reel/C63tdBQr5_Q/")])
W("foodpanda_p", "foodpanda", "外送平台平面", None, P, "retail",
  alt=[("雲端相簿", "https://drive.google.com/drive/folders/1OBNHxINLv4Hk7CvIbpmhByfqoOyd0LQY")])
W("agete", "agete", "日本百貨飾品", None, P, "fashion",
  alt=[("雲端相簿", "https://drive.google.com/drive/folders/13s5u6nYHKEPOmLGC2-JT7IrXg9gqqPPp")])
W("clarks", "Clarks", "休閒鞋", None, P, "fashion",
  alt=[("品牌網頁", "https://www.clarkstaiwan.tw/SalePage/Index/8577513")])
W("seven_pts", "7-ELEVEN", "集點平面", None, P, "retail")
W("iroo", "iROO", "瑜珈服", None, P, "fashion")
W("ikea", "IKEA", "平面", None, P, "home")
W("medeformer", "媚登峯", "平面", None, P, "beauty")
W("lorinya", "蘿琳亞", "塑身衣", None, P, "fashion")
W("quaker_drink", "桂格", "人蔘飲平面", None, P, "health")
W("rtmart", "大潤發・寶家", "平面", None, P, "retail")
W("tokuyo", "Tokuyo", "滑步機｜健身器材平面", None, P, "home", "sport")
W("irent_mom", "iRent", "母親節", 2024, P, "travel", "mom")
W("mcd", "麥當勞", "新聞稿平面", None, P, "food")
W("bivega", "拜維佳", "B 群發泡錠｜神清氣爽 OL 篇", None, "print tvc", "health", "ol",
  src=r"食品_\活出自己的精彩*.mp4")

# ---------------------------------------------------------------- YouTube copies
# Works that only had a public YouTube cut. The owner downloaded them on
# 2026-12-04 into SRC_ROOT\YouTube, so they get local hover loops too.
YT_SRC = {
    "cht": r"YouTube\中華電信│HiNet光世代│給我一個穩 讓愛更靠近 (30秒)\*.mp4",
    "sampo_mw": r"YouTube\Sampo🐟蒸烘烤微波爐RE-N205PDW🐟你的【料理長】 料理一手掌握！！\*.mp4",
    "centrum": r"YouTube\2025善存｜益生菌｜邱彩妮_媽媽\*.mp4",
    "qiaohu": r"YouTube\2025巧連智｜巧虎媽｜邱彩妮\*.mp4",
    "otrivin": r"YouTube\關鍵時刻鼻塞 就讓歐治鼻來救場 5分鐘緩解鼻塞 ！\*.mp4",
    "ndc": r"YouTube\國發會｜創業計畫｜邱彩妮 演員\*.mp4",
    "lbion": r"YouTube\日本Lbion化妝水｜邱彩妮｜手模\*.mp4",
    "oneboy": r"YouTube\ONE BOY冰鋒衣6.0，穿了 真的不一樣\*.mp4",
    "idio": r"YouTube\CF｜IDIO '橙纖凍'｜頂樓先生Mr.Rooftop\*.mp4",
    "funai": r"YouTube\【船井burner極纖錠】林心如高效管理體態_去你的體脂肪，3降脂1穩醣\*.mp4",
    "sampo_oven": r"YouTube\Sampo🍕隱藏發熱管電烤箱🍰KZ-XC21B 優雅掌握你的廚房節奏\*.mp4",
    "unitedway": r"YouTube\【聯合勸募一日捐】尋找公益標準答案¦ 陳柏霖邀請你加入1日捐幫助弱勢朋友365天💞\*.mp4",
    "sks": r"YouTube\中保科技集團簡介(未來篇)\*.mp4",
    "loreal": r"YouTube\巴黎萊雅 #紫熨斗PRO #全新品牌肌膚代言人 #楊謹華    首推最強撫紋單品\*.mp4",
    "ty_lotus": r"YouTube\2024桃園蓮花季 30秒CF廣告\*.webm",
    "yungshin": r"YouTube\永信藥品 時刻在乎篇 30sec HQ\*.mp4",
    "smarter": r"YouTube\【超能淨顏洗卸凝露】天使和惡魔在腦海中糾結？👿最後的選擇會\*.mp4",
    "chaoyang": r"YouTube\做對一個選擇，比努力更重要｜如何給孩子最好的\*.mp4",
    "happygo": r"YouTube\HAPPY GO 地球母親日\*.mp4",
    "lienshuo": r"YouTube\CF-2023｜聯碩冷氣_汰舊換新篇｜牧羊人影像 SheepManImage\*.mp4",
    "lima": r"YouTube\原住民商店LiMA ¦邱彩妮 演員\*.mp4",
    "huggies": r"YouTube\尿布的零著感體驗【好奇小森林紙尿褲】\*.mp4",
    "biore_spray": r"YouTube\💥日本熱銷的話題新品 #Bioré含水防曬水珠噴霧 強勢登台💥\*.mp4",
    "zhang": r"YouTube\樟之物語【洗對臉 聽好歌】 100秒完整篇\*.mp4",
    "jueshi": r"YouTube\絕世好凍 正片40s完整版\*.mkv",
    "linfengying": r"YouTube\林鳳營 X 楊謹華｜美好生活，好好感受濃純香\*.mp4",
    "acer": r"YouTube\The NEW Aspire Vero is Now Made with 40% Recycled Material ¦ Acer\*.mp4",
    "omnia": r"YouTube\Omnia X MagSafe 車用磁吸無線充電器｜車用快充頭最強大、最全能、最多功能的車充用品\*.mp4",
    "ozio": r"YouTube\final OZIO 年代保養篇 35秒\*.mp4",
    "ntpc": r"YouTube\邱彩妮｜新北市社會局公益形象\*.mp4",
    "tfc": r"YouTube\創造生命~讓愛延續，TFC百分百服務只為每個想要求孕的你\*.mp4",
    "compeed": r"YouTube\康威多愛膚人工皮 │全家大小篇\*.mp4",
    "taiyen": r"YouTube\台塩海洋鹼性離子水最新品牌廣告\*.mp4",
    "benq_trevolo": r"YouTube\在家打造最自然的外語環境｜BenQ treVolo U 語言學習喇叭\*.mp4",
    "fujia": r"YouTube\富佳生技_艾卡爾新冠病毒家用檢測_形象影片\*.mp4",
    "dennai": r"YouTube\20220630德恩奈 x 大頭兒挺你大口享樂篇20秒\*.mp4",
    "qgas": r"YouTube\Q.GAS廣告(家庭篇)\*.mp4",
    "tiandi": r"YouTube\桂格天地合補_一起篇_30秒\*.mp4",
    "meiji": r"YouTube\明治巧克力  治造美好篇\*.mp4",
    "px_stamp": r"YouTube\【全聯福利中心】2022全店印花 - 德國雙人 重磅回歸篇\*.mp4",
    "brands_xb": r"YouTube\【心焙雞精】用心上市篇\*.mp4",
    "aroma": r"YouTube\Aroma Housewares 4-Cups (Cooked)⁄1Qt.  Rice& Grain Cooker [[]ARC-302NG⁄NGP⁄NGB]\*.mp4",
    "philips": r"YouTube\邱彩妮 2021 飛利浦｜人妻角色\*.mp4",
    "bedworld": r"YouTube\床的世界2021年終慶 楓葉篇\*.mp4",
    "inada": r"YouTube\邱彩妮｜稻田INADA ¦按摩椅 ¦體重計篇 TVC60秒 ¦人妻的嘮叨篇\*.mp4",
    "moi_rent": r"YouTube\110年度公益出租人謝謝你篇(110年住宅法修正前) 國語\*.mp4",
    "judge": r"YouTube\國民法官：吳念真牛奶篇\*.mp4",
    "huayang": r"YouTube\花漾萬金（品蟹泡湯賞杜鵑）\*.mp4",
    "drcare": r"YouTube\因為在乎，所以守護 Be your Dr.CARE X 品牌大使曹佑寧\*.mp4",
    "joyoung": r"YouTube\LINE FRIENDS萌廚報到，讓九陽陪你一起玩轉廚房！\*.mp4",
    "buffalo": r"YouTube\牛頭牌全智能原味鍋｜功能介紹與操作說明\*.mp4",
    "darlie": r"YouTube\快來跟黑人牙膏一起高酵亮白✨\*.mp4",
    "ferri": r"YouTube\Ferri Jewelry 斐儷珠寶｜邱彩妮 手模\*.mp4",
    "fuji": r"YouTube\FUJI 愛沙發 FG-925 飛機篇 feat 林依晨\*.mp4",
    "googlemini": r"YouTube\邱彩妮 Google  Mini智慧家電 ¦雙人瑜珈篇\*.mp4",
    "kirin": r"YouTube\KIRIN 2020 ｜午後の紅茶・美好午後，對自己好一點 New！無糖紅茶全新上市\*.mp4",
    "amway_bruno": r"YouTube\All Day優蛋白｜超人氣推薦_BRUNO多功能低溫烹調機\*.mp4",
    "philips_pot": r"YouTube\【飛利浦智慧萬用鍋】粽子好吃的秘訣？！一鍋到底輕鬆完成美味的古早味肉粽和紅豆甜粽－ Philips All-in-One cooker HD2140\*.mkv",
    "brands_clam": r"YouTube\白蘭氏 ¦蜆精 ¦邱采妮 ¦演員\*.mp4",
    "anxin": r"YouTube\【#安信建經】2020 品牌形象廣告\*.mp4",
    "marathon": r"YouTube\2020 TAIPEI MARATHON\*.mp4",
    "selfdrive": r"YouTube\臺灣自駕挑戰賽－自駕車幸福接駁篇\*.mp4",
    "bodyshop": r"YouTube\The Body Shop 攜手勵馨基金會│ Speak up! 勇敢說出來!\*.webm",
    "chiayi": r"YouTube\📣 2020管樂搖滾BAR 🎶🎵振奮篇\*.mp4",
    "tianjiao": r"YouTube\三立台劇 ¦天之嬌女 ¦歐速纖 ¦邱彩妮 ¦演員\*.mp4",
    "neulive": r"YouTube\2019 ¦紐力活 葡萄糖胺形象篇 ¦邱彩妮¦ 30sTVC\*.mp4",
    "penghu": r"YouTube\農漁局 ¦澎湖觀光¦ 邱彩妮 ¦演員\*.mp4",
    "daiyu": r"YouTube\“大裕“三支雨傘標消炎止痛錠400毫克\*.mp4",
    "kuangchuan": r"YouTube\光泉調味乳飲❤【家的滋味－全集】\*.mp4",
    "weidale": r"YouTube\鄭杏泰胃達樂－胃什麼篇30s\*.mp4",
    "utrust": r"YouTube\【有巢氏2019全新電視廣告．完整版】\*.mp4",
    "coco": r"YouTube\201905 CoCo搖滾生日趴 滿足渴望篇\*.mp4",
    "neuter": r"YouTube\【要絕育】毛孩不能亂亂篇 中英文字幕（HQ）\*.mp4",
    "ohta": r"YouTube\太田水素工坊\*.mp4",
    "wra": r"YouTube\前瞻水環境建設 未來篇\*.mp4",
    "metro_culture": r"YouTube\臺北捷運廣告影片 MRT TVCF 男女篇 (主演;古程丰 邱玫玉)\*.mp4",
    "energy": r"YouTube\能源選擇─工作團隊面試甄選篇\*.mp4",
    "pizzahut": r"YouTube\必勝客皇家起司七重奏,一起Cheese 更歡樂!\*.mp4",
    "amway_pot": r"YouTube\安麗_zHUUt_CpuLg\*.mp4",
}
for _w in WORKS:
    if not _w["src"] and _w["key"] in YT_SRC:
        _w["src"] = YT_SRC[_w["key"]]

# ---------------------------------------------------------------- loop windows
# (start s, length s) picked frame by frame so the hover loop shows her, not the
# lead, a child or the product. Entries marked "?" are a best guess at which
# person she plays: the artist should confirm them. Hand works tagged celeb=
# show only the hands or the product, never the celebrity (portrait rights).
CLIP = {
    "niangjia": (0.3, 5),       # ? one of the three women before the doctor card
    "px_hotpot": (3.8, 1.4),    # ? family at the table, before the red-jacket man cuts in
    "rinnai": (5.4, 5),         # bath scene, pink bow and shiba
    "jusheng": (40.0, 5),       # kitchen scenes with 溫昇豪
    "hualien": (21.5, 5),       # mum close-up
    "tourism_th": (29.0, 3.5),  # ? woman in the IG photo
    "pome": (68.2, 2.0),        # ? woman with the man
    "weider": (24.85, 1.7),      # dancing in the centre
    "aov": (11.45, 1.4),        # leather jacket, her only close shot
    "omron": (26.0, 3.5),       # mum at the end card
    "hot": (12.75, 1.5),        # passenger in the straw hat
    "shenpu": (25.0, 3.0),      # drinking
    "sienta": (12.2, 0.85),      # blonde wig in pink, before the car shot
    "taopan": (83.8, 2.6),        # ? wife (or the waitress)
    "chagall": (38.6, 5),       # mum on the bed
    "mv_michael": (84.0, 2.8),  # ? woman beside 光良
    "mv_joi": (136.0, 5),       # ? birthday party friends
    "mv_rainie": (10.0, 1.8),   # ? friend in the striped top
    "mv_alex": (66.0, 5),       # ? women by the car
    "trplus": (4.8, 3.2),       # wide shot with the man, her at the left, before the caption card
    "katina": (4.05, 2.0),      # hands cutting the bag
    "metro_jieke": (51.3, 2.55),    # ? mum in the family selfie
    "dv": (4.0, 0.95),           # pink dress, long hair
    "farglory": (21.25, 2.6),   # orange scarf on the exercise bike
    "lpga": (10.85, 1.85),      # white blouse, pink skirt
    "esteelauder": (23.3, 2.8), # dropper on the hand, then rubbing
    "bivega": (0.0, 2.4),       # train, then the gym
    "media_petal": (1.75, 1.9), # fingers in the cream
    "eva_skyshop": (11.9, 2.7), # orange lounge
    "wuming": (7.5, 2.8),
    "judicial": (6.5, 2.4),
    "metro_fresh": (3.8, 2.3),
    "anbu": (7.0, 4.0),
    "ohtrust": (7.5, 2.4),
    "px_bread": (5.8, 2.2),     # ? woman in the blue blouse eating the sandwich
    "miaoershu": (17.0, 2.5),   # ? two researchers in lab coats, before the product shot
    "sinyi": (19.0, 4.5),       # ? mum in the checked shirt hugging the boy
    "cleverin": (17.0, 1.9),    # ? woman in the split-screen bathroom
    "fresh": (1.2, 1.45),       # ? long hair, white top, eyes closed
    # YouTube-only works (windows picked from frame scans; [low] and ? are guesses)
    "cht": (11.6, 1.0),                 # mom in pink apron cooking [med]
    "centrum": (11.85, 3.4),          # ? family dancing, mom on the right, small [low]
    "ndc": (0.6, 2.25),               # ? grey-blue shirt woman seated, then close-up [low]
    "unitedway": (36.1, 3.5),         # yellow shirt close-up talking with 陳柏霖 [med]
    "ty_lotus": (4.65, 2.3),          # white shirt woman with camera in lotus field [high]
    "smarter": (35, 2.8),             # white tee headband woman with cleanser, smiling [high]
    "lienshuo": (31.25, 2.7),         # bun white tee close-up holding papers [high]
    "biore_spray": (8.45, 1.4),       # hand pressing the spray against the sky (celeb: no face)
    "linfengying": (9.92, 0.8),       # milk pouring into the glass (celeb: no face)
    "ozio": (26.85, 3),               # headband close-up pressing face, smiling [med]
    "compeed": (4.95, 1.9),           # ? mom cutting vegetables, cut finger [low]
    "fujia": (48.85, 2.55),           # braided close-up with red item, smiling [high]
    "tiandi": (24.9, 2.5),            # lilac top hugging grandma, family sofa [med]
    "px_stamp": (8.6, 3.1),           # hands cutting apple and cucumber [high]
    "moi_rent": (6.5, 1.8),           # the mother, family sofa shot only
    "drcare": (1.9, 3.5),             # hand reaching, hand over hand close-up [med]
    "darlie": (0.2, 0.7),                 # fingertip touching the box only
    "googlemini": (4.1, 3.4),         # blue sweater close-up on sofa [high]
    "philips_pot": (88.35, 2.55),     # hands wrapping zongzi [high]
    "marathon": (115.1, 2.6),         # orange sports bra runner leading the pack [med]
    "chiayi": (0.1, 3.05),            # laundry woman, close-up singing [med]
    "penghu": (9.85, 2.8),            # braided mom in apron close-up smiling [high]
    "weidale": (9.1, 3.8),            # office worker stomach ache then drinking [high]
    "neuter": (0.3, 2.6),             # red sweater waving with boyfriend, family [med]
    "metro_culture": (54.6, 2.9),     # ponytail profile close-up [med]
    "qiaohu": (20.9, 2.6),            # ? mom reading a picture book to her daughter [med]
    "lbion": (7, 4),                  # open palm, then cupped hands with water [high]
    "funai": (9.95, 0.85),                # hand pressing the glowing button, before the formula graphic (celeb: no face)
    "sks": (82.6, 2.8),               # ? mom holding the baby (wide family shot) [low]
    "chaoyang": (0.3, 3.4),           # mom helping her son write [med]
    "lima": (34.3, 2.4),              # woman in orange overall sniffing a spice jar [med]
    "zhang": (22.1, 2.3),             # hand grasping the soap, then lathering [med]
    "acer": (46.4, 3),                # hands opening the packaging box [med]
    "ntpc": (5.1, 2.5),               # ? volunteer in pink vest swiping a card [low]
    "taiyen": (21.9, 3),              # ? woman jogging on the bridge (back view) [low]
    "dennai": (8, 3.2),               # mom in pink with her daughter, OK sign [med]
    "brands_xb": (0.01, 1.7),           # cupped hands only, before the cup shot
    "bedworld": (3.3, 2.4),           # woman in beret laughing on the bed [med]
    "judge": (154.2, 3.4),            # young woman in white blouse at the restaurant table [med]
    "joyoung": (15.0, 1.3),           # hands with the folding cup [med]
    "ferri": (17.1, 3.6),             # hand reaching for the necklace, ring sliding on [high]
    "kirin": (0.01, 1.35),             # hand reaching for the bottle only
    "brands_clam": (14.45, 2.4),      # nurse in green scrubs smiling [med]
    "selfdrive": (175.4, 3.5),        # pregnant woman close-up smiling [med]
    "tianjiao": (3.1, 2.5),           # ? three women in dresses [low]
    "daiyu": (39.55, 2.4),            # ? woman in pink dress, hands on belly [low]
    "utrust": (10.95, 2),             # wife in beige top close-up [med]
    "ohta": (21.2, 3.5),              # ? woman in lavender top on the sofa [low]
    "energy": (47.65, 3.4),           # ? wind-power candidate in white suit [low]
    "sampo_mw": (16.55, 3.1),         # hands sprinkling herbs on the fish (vertical video) [high]
    "otrivin": (7.7, 2.45),           # housewife in blue apron, pinching her nose, face close-up [med]
    "oneboy": (10.3, 1.3),            # hand zipping the jacket, arm against the sky (celeb: no face)
    "sampo_oven": (12.6, 3.5),        # hands pushing the tray into the oven, pressing the panel [high]
    "loreal": (0.6, 1.0),             # hand holding the tube (celeb: no face)
    "yungshin": (19.52, 2),           # ? caregiver in blue uniform smiling at the elder [low]
    "happygo": (29.7, 3.6),           # mum in beige dress with her son at the HAPPY GO kiosk [med]
    "huggies": (11.0, 2.8),           # hand stroking the baby's skin only [high]
    "omnia": (14.25, 3),              # hands turning the MagSafe stand, tapping the phone [med]
    "tfc": (28.3, 3.25),              # wife with long curls smiling beside her husband [high]
    "benq_trevolo": (73.15, 2.95),    # mum with ponytail and daughter with the tablet on the bed [med]
    "qgas": (30.3, 3.8),              # wife in beige cardigan on the sofa beside her husband [high]
    "meiji": (1.65, 0.75),            # hands opening the notebook only
    "aroma": (12.7, 3.8),             # hands scooping grains, then rice from the pot [high]
    "inada": (4.4, 3),                # wife in apron on the husband's back, then her close-up [high]
    "huayang": (26.5, 1.7),           # ? woman in light green top at the hotpot table [low]
    "buffalo": (196.95, 3.5),         # hands pressing and turning the lid knob [high]
    "amway_bruno": (44.8, 3),         # hands pouring the drink into the glass [high]
    "anxin": (4.85, 3.8),             # young wife in pink cardigan beside her husband [med]
    "bodyshop": (77, 3.5),            # mum with long curls on the sofa, texting then calling [med]
    "neulive": (6.75, 1.45),          # ? young woman in yellow top smiling in the crowd [low]
    "kuangchuan": (275.3, 3.1),       # mum in pink cardigan over her son's shoulder [med]
    "coco": (14.1, 2.25),             # woman in pink cardigan with bubble tea in the crowd [med]
    "wra": (160.6, 3.2),              # woman in pink sports top drinking by the lake [med]
    "pizzahut": (0.6, 3.3),           # ? two young women with pizza in the front row [low]
    "kige": (52.8, 1.85),              # her with the sleeping girl, before the cut
    "amway_pot": (7.0, 2.4),          # hands lifting the lid, before the cut
    "shengli": (12.1, 4.7),
    "linetoday": (6.4, 1.15),
    "carrefour": (8.7, 1.3),          # ? red cardigan beside the man, before the mall scene
    "ty_women": (3.5, 3.4),           # ? long wavy hair on the phone, then with the clipboard
    "mv_jj": (572.2, 5.0),            # schoolgirl with the bob at the classroom desk
}
for _w in WORKS:
    if _w["key"] in CLIP:
        _w["clip"] = CLIP[_w["key"]]
