"""Names drawn as graphics, one table each: every copy of a picture (tools/gfx.py) is drawn from here.

Rules (glossary.md): 豚 read "ton" -> "-ton"; ブタ/ブー -> a pig word inside the real race's English name.
"""

# (grade, Japanese, English) in D/TIM/RACE_TIT.AMI order. The comment names the real race where the pun needs it.
RACES = [
    (1, "フェブタリーステークス", "Feboary Stakes"),  # February Stakes
    (1, "桜豚賞", "Sakura Pig Prize"),
    (1, "皐月豚賞", "Satsuki Pig Prize"),
    (1, "天豚賞（春）", "Royal Hog (Spring)"),  # Tenno Sho
    (1, "PIGマイルカップ", "PIG Mile Cup"),
    (1, "高豚宮杯", "Takaton Palace Cup"),
    (1, "優駿豚（オーブタ）", "Yushun Sows (Oinks)"),  # Oaks
    (1, "東京優豚（ダーブー）", "Tokyo Hogs (Derboar)"),  # Derby
    (1, "安豚記念", "Yasuton Memorial"),
    (1, "宝豚記念", "Takaraton Memorial"),
    (1, "秋豚賞", "Autumn Pig Prize"),
    (1, "天豚賞（秋）", "Royal Hog (Autumn)"),
    (1, "菊豚賞", "Kiku Pig Prize"),
    (1, "ブタザマス女王杯", "Elizaboar Queen Cup"),  # Queen Elizabeth II Cup
    (1, "マイルチャンピオンピッグ", "Mile Champion Pig"),
    (1, "ジャトンカップ", "Japork Cup"),  # Japan Cup
    (1, "阪豚ステークス", "Hanton Stakes"),
    (1, "朝豚ステークス", "Asaton Stakes"),
    (1, "スブタダスステークス", "Sporkters Stakes"),  # Sprinters Stakes
    (1, "有豚記念", "Ariton Memorial"),
    (2, "新豚杯", "Shinton Cup"),
    (2, "如月豚賞", "Kisaragi Pig Prize"),
    (2, "京豚記念", "Kyoton Memorial"),
    (2, "弥生豚賞", "Yayoi Pig Prize"),
    (2, "報豚杯特別", "Hoton Cup Special"),
    (2, "スブタングステークス", "Sproink Stakes"),  # Spring Stakes
    (2, "日豚賞", "Nitton Prize"),
    (2, "大豚杯", "Daiton Cup"),
    (2, "サンブタ賞特別", "Sanpig Prize Special"),
    (2, "ニューブターランドトライアルステークス", "New Sowland Stakes"),  # New Zealand Trophy
    (2, "金豚賞", "Golden Pig Prize"),
    (2, "目豚杯", "Meton Cup"),
    (2, "鳴豚記念", "Naruton Memorial"),
    (2, "札豚記念", "Satton Memorial"),
    (2, "朝豚チャレンジカップ", "Asaton Challenge Cup"),
    (2, "産豚賞オールカマー", "Santon All Comers"),
    (2, "新豚新聞杯", "Shinton News Cup"),
    (2, "ロースステークス", "Roast Stakes"),  # Rose Stakes; ロース = pork loin
    (2, "京豚大賞典", "Kyoton Grand Prix"),
    (2, "京豚新聞杯", "Kyoton News Cup"),
    (2, "ブタリー杯ステークス", "Hogly Cup Stakes"),  # Daily Hai
    (2, "スブタステークス", "Swine Stakes"),  # Swan Stakes
    (2, "アレゼンブタ共和国杯", "Argenswine Cup"),  # Copa Republica Argentina
    (2, "PIG賞", "PIG Prize"),
    (2, "豚海ウインターステークス", "Tonkai Winter Stakes"),
    (2, "阪豚特別", "Hanton Special"),
    (3, "中豚金杯", "Nakaton Gold Cup"),
    (3, "京豚金杯", "Kyoton Gold Cup"),
    (3, "ブターネットステークス", "Hamnet Stakes"),  # Garnet Stakes
    (3, "シンブタ記念", "Shinbuta Memorial"),
    (3, "ブターンカップ", "Sow Queen Cup"),  # Queen Cup
    (3, "京豚特別", "Kyoton Special"),
    (3, "東豚新聞杯", "Toton News Cup"),
    (3, "共同通豚杯", "Kyodo Newspig Cup"),
    (3, "ダイヤモトンステークス", "Diahamond Stakes"),
    (3, "中豚ステークス", "Nakaton Stakes"),
    (3, "アーリンブタカップ", "Arlingham Cup"),  # Arlington Cup
    (3, "チューリップタ賞", "Tulipig Prize"),
    (3, "ブータステークス", "Boota Stakes"),
    (3, "中豚記念", "Nakaton Memorial"),
    (3, "毎豚杯", "Maiton Cup"),
    (3, "クリスブタカップ", "Crispork Cup"),  # Crystal Cup
    (3, "ブーター卿チャレンジトロフィー", "Lord Derboar Trophy"),  # Lord Derby Challenge Trophy
    (3, "ブタキオンステークス", "Tachyoink Stakes"),
    (3, "ブタロードステークス", "Hog Road Stakes"),
    (3, "青豚賞", "Blue Pig Prize"),
    (3, "アンブタレスステークス", "Hamtares Stakes"),  # Antares Stakes
    (3, "スブタリングカップ", "Sporkling Cup"),
    (3, "武豚野ステークス", "Muton Stakes"),
    (3, "エブタムカップ", "Epsham Cup"),  # Epsom Cup
    (3, "ブターメイドステークス", "Boarmaid Stakes"),  # Mermaid Stakes
    (3, "ラジオ豚賞", "Radio Pig Prize"),
    (3, "函豚記念", "Hakoton Memorial"),
    (3, "タナブタ賞", "Tanabuta Prize"),
    (3, "函豚スプリントステークス", "Hakoton Sprint Stakes"),
    (3, "豚九州記念", "Tonkyushu Memorial"),
    (3, "函豚ステークス", "Hakoton Stakes"),
    (3, "関豚記念", "Kanton Memorial"),
    (3, "子豚記念", "Piglet Memorial"),
    (3, "新豚記念", "Shinton Memorial"),
    (3, "新豚ステークス", "Shinton Stakes"),
    (3, "子豚ステークス", "Piglet Stakes"),
    (3, "オーブタムハンデキャップ", "Hogtumn Handicap"),
    (3, "札豚ステークス", "Satton Stakes"),
    (3, "時豚通信杯クイーンステークス", "Jiton Queen Stakes"),
    (3, "センブタルステークス", "Centoink Stakes"),  # Centaur Stakes
    (3, "ブタコーンステークス", "Pigcorn Stakes"),  # Unicorn Stakes
    (3, "府豚ステークス", "Futon Stakes"),
    (3, "福豚記念", "Fukuton Memorial"),
    (3, "シリブタステークス", "Sowrius Stakes"),  # Sirius Stakes
    (1, "ぶぅリーダーズカップ", "Boareeders Cup"),  # Breeders' Cup
]
OPEN = -1
# Index into RACES for each strip of the other sets.
SH_ORDER = [83] + list(range(1, 52)) + [i + 1 for i in range(52, 82)] + [0] + [i + 1 for i in range(83, 89)]  # then #92 = 52
BARN03_ORDER = [46, 47, 48, 49, 20, 50, 51, 52, 21, 53, 22, 54, 0, 55, 56, 57, 23, 58, 24, 59, 25, 60, 26, 61, 27, 62, 1, 63,
                2, 28, 3, 64, 29, 65, 66, 67, 4, 68, 5, 30, 6, 69, 7, 31, 8, 32, 70, 71, 72, 73, 9, 74, 75, 76, 77, 78, 33,
                79, 80, 81, 82, 34, 35, 36, 83, 37, 84, 85, 86, 38, 87, 39, 40, 10, 41, 11, 42, 12, 13, 88, 14, 43, 15, 44,
                16, 89, 17, 45, 18, 19, OPEN]

# In D/MAP/BARN01.AMI #116.. order (= the feed descriptions' order).
FEEDS = [
    ("お蝶DX", "Butterfly DX"), ("カルシウムバンバン", "Calcium Bam-Bam"), ("モリモリプリプリ", "Brawny & Bouncy"),
    ("スピードビュービュー", "Speed Whoosh"), ("激辛メロディー", "Super-Hot Melody"),
    ("マルマルマイティー", "Roly-Poly Mighty"), ("キュートでキュー", "Cute on Cue"), ("モリモリドンドン", "Brawny Boom-Boom"),
    ("極太君", "Mr. Extra-Thick"), ("エレガントエレーン", "Elegant Elaine"), ("リョウダケアルアル", "Nothing But Bulk"),
    ("貧乏の味方", "Poor Pig's Pal"), ("ボーンプロテクター", "Bone Protector"), ("王者", "The Champion"),
    ("パワフルボディー", "Powerful Body"), ("ウルトラダッシュ", "Ultra Dash"), ("プラズマハート", "Plasma Heart"),
    ("隠密", "Stealth Ninja"), ("裸足のメロス", "Barefoot Melos"), ("大根足", "Daikon Legs"),
    ("愛の伝道者", "Apostle of Love"), ("黒き万力", "Black Vise"), ("食欲の秋", "Autumn Appetite"),
    ("馬ウマうまー", "Horsey Yum-Yum"), ("秘密の餌", "Secret Feed"), ("無敵ング", "Invinci-King"),
    ("温泉饅頭", "Hot Spring Buns"), ("根性の素", "Essence of Guts"), ("ツカレスキリ！", "Fatigue-B-Gone!"),
    ("これでいいのだ！", "This'll Do Fine!"),
]
# D/MAP/CERE_02.AMI #9..#38 as numbers into FEEDS (the original draws リョウダケアルアル twice and has no 食欲の秋).
CERE_FEEDS = [21, 25, 29, 13, 14, 24, 0, 2, 15, 16, 10, 17, 20, 5, 23, 18, 27, 12, 7, 3, 4, 1, 8, 6, 26, 9, 28, 10, 19, 11]
NO_BONUS = "No Bonus Prize"

PIGS = ["Narita Boo", "Fuji Kinton", "Sakura", "Mayano Pig", "Anarai Roast", "Yuri", "Bootalion", "Ruri-Ruri",
        "Black Porker", "Bubble Pork Fellow", "Boo Boo Z", "Strawberry Pinkboo", "Let's & Boo", "Speed Booy",
        "Twin Turboo", "Meiner Boot", "Giga Boon", "Pikaboo"]
CR_PIGS = [7, 1, 2, 3, 4, 5, 6, 0] + list(range(8, 18)) + list(range(18))  # D/S/CR.AMI #2..#37
SLE_PIGS = {0: 4, 1: 9, 2: 8, 3: 6, 4: 1, 5: 3, 6: 0, 7: 2, 8: 5, 9: 10, 11: 7}  # D/E/SLE.AMI picture: PIGS number

COURSES = {"外山": "Toyama", "東": "Azuma", "富士": "Fuji", "鈴鹿": "Suzuka", "錦乃": "Nishikino", "中央": "Chuo"}
CR_COURSES = ["中央", "東", "富士", "鈴鹿", "錦乃", "外山"]  # D/S/CR.AMI #38..#43
HUB_COURSES = ["外山", "東", "富士", "鈴鹿", "錦乃", "中央"]  # D/Z/K_MEM.AMI #23..#28 and D/Z/K_{season}.AMI #0..#5

CROWNS = {"ビュービュー": "Whoosh", "カチカチ": "Rock-Hard", "モリモリ": "Brawny", "メラメラ": "Blazing", "デタデタ": "Ta-Da"}
CEREM_CROWNS = ["ビュービュー", "カチカチ", "モリモリ", "メラメラ", "デタデタ"]  # D/K/CEREM.AMI #0..#4
END_CROWNS = ["ビュービュー", "モリモリ", "デタデタ", "メラメラ", "カチカチ"]

MINIGAMES = {"BEN": "BENCH PRESS", "BOX": "BOXING", "BUN": "BUNGEE JUMP", "DASH": "DASH", "FRI": "FRISBEE",
             "HURD": "HURDLES", "KON": "HEAVY KONDARA", "SWIM": "SWIMMING", "TILE": "TILE BREAKING"}
TEMPERS = ["Timid", "Weak", "So-So", "Decent", "Fierce"]

# D/S/ENDING.AMI #16..#21: one line per 16 px row.
ROLES = ["Cast", "Staff", "Planning", "Original Concept", "Direction", "Scenario", "Programming", "Character Design",
         "Graphics", "Sound", "Advertising, Package, Manual", "Special Thanks", "In Cooperation With", "Shangri-La",
         None, "The End"]
CAST = [("Ryoko", "Maria Kawamura"), ("Narita Boo", "Rena Yukie"), ("Sakura", "Jun Kitahara"),
        ("Ruri-Ruri", "Miyuki Ogino"), ("Announcer", "Kiyomitsu Mizuuchi"), ("Ryoko's Brother", "Osamu Hosoi"),
        ("Bearded Old Man", "Senta Kameari"), ("Black Porker", "Kazuo Oka"), ("Mayano Pig", "Junji Kitajima"),
        ("Anarai Roast", "Osamu Hosoi"), ("Fuji Kinton", "Tomohiro Tashiro"), ("Bubble Pork Fellow", "Yuto Kazama"),
        ("Bootalion", "Junji Kitajima"), ("Yuri", "Jun Kitahara"), ("Boo Boo Z", "Senta Kameari")]
THANKS_1 = ["CHIHARU", "HIROKO", "Baki Kishikawa-kun", "Way to Go, Oga-kun", "Cube", "Arts Vision"]
STAFF_1 = ["Uchiyama Shiny Day!", "Toshihiro Shiraishi", "Naruhiko Adachi", "World-Fixer Sato (Day)", "Shigeaki Suzuki",
           "Cazalla Mae-Ryun", "Bleep-Bloop Rudolf Hisada", "Mikan Noto", "Fanfan Sokota", "General Winter Yukinori Akiyama",
           "Big Brother!", "H. KO-DA", "Arietta Hirarinte", "Inspector Shimogawara", "Taira", "Pixie Mori-Kinton"]
STAFF_2 = ["Bitch-chan Taguchi", "Violence Hijikata", "Surashi Kiasama", "Joyful Kon!", "Screaming Hiraga-san",
           "Techno Beppu", "BAN", "Ishii", "Nishida", "Jim Ikedo-san", "Golgo Udon Ideura", "Yoshi Sway!", "Uemura-sa!",
           "Normal Izawa", "KOH", "TTC Nojima"]
