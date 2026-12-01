"""御祭神の表記ゆれ → アプリの図鑑 id"""
KEYS = [
    ("天照", "amaterasu"), ("豊受", "toyouke"), ("豊宇気", "toyouke"),
    ("須佐之男", "susanoo"), ("素戔嗚", "susanoo"), ("素盞嗚", "susanoo"), ("建速須佐", "susanoo"), ("スサノオ", "susanoo"), ("牛頭天王", "susanoo"),
    ("櫛稲田", "kushinada"), ("奇稲田", "kushinada"), ("櫛名田", "kushinada"),
    ("大国主", "okuninushi"), ("大己貴", "okuninushi"), ("大穴牟遅", "okuninushi"),
    ("少彦名", "sukunahikona"), ("少名毘古那", "sukunahikona"),
    ("伊弉諾", "izanagi"), ("伊邪那岐", "izanagi"), ("イザナギ", "izanagi"),
    ("伊弉冉", "izanami"), ("伊邪那美", "izanami"), ("イザナミ", "izanami"),
    ("瓊瓊杵", "ninigi"), ("邇邇芸", "ninigi"), ("ニニギ", "ninigi"),
    ("木花", "konohanasakuya"), ("木之花", "konohanasakuya"), ("浅間大神", "konohanasakuya"),
    ("宇迦之御魂", "ukanomitama"), ("倉稲魂", "ukanomitama"), ("稲荷", "ukanomitama"),
    ("八幡", "hachiman"), ("応神天皇", "hachiman"), ("誉田別", "hachiman"),
    ("菅原道真", "tenjin"), ("天満", "tenjin"), ("天神", "tenjin"),
    ("猿田彦", "sarutahiko"), ("猿田毘古", "sarutahiko"),
    ("宇受売", "amenouzume"), ("宇須売", "amenouzume"), ("鈿女", "amenouzume"),
    ("思兼", "omoikane"), ("八意思兼", "omoikane"),
    ("武甕槌", "takemikazuchi"), ("建御雷", "takemikazuchi"), ("タケミカヅチ", "takemikazuchi"),
    ("経津主", "futsunushi"),
    ("事代主", "ebisu"), ("恵比寿", "ebisu"), ("蛭子", "ebisu"), ("えびす", "ebisu"),
    ("大黒", "daikoku"),
    ("市杵島", "benzaiten"), ("弁財天", "benzaiten"), ("弁才天", "benzaiten"),
    ("宗像", "munakata"), ("田心姫", "munakata"), ("湍津姫", "munakata"), ("多紀理", "munakata"),
    ("住吉", "sumiyoshi"), ("底筒男", "sumiyoshi"), ("中筒男", "sumiyoshi"), ("表筒男", "sumiyoshi"),
    ("大物主", "kotohira"), ("金毘羅", "kotohira"),
    ("大山咋", "hie"), ("大山昨", "hie"),
    ("熊野", "kumano"), ("家都美御子", "kumano"), ("速玉", "kumano"), ("夫須美", "kumano"),
    ("建御名方", "suwa"), ("諏訪", "suwa"),
    ("迦具土", "kagutsuchi"), ("軻遇突智", "kagutsuchi"), ("火産霊", "kagutsuchi"),
    ("菊理", "kukurihime"), ("白山比", "kukurihime"),
    ("玉依", "tamayori"),
    ("田道間守", "tajimamori"),
]

SKIP = {"A級戦犯"}

# 仏さま（本尊）
KEYS += [
    ("千手", "senju"), ("虚空蔵", "kokuzo"), ("文殊", "monju"), ("普賢", "fugen"), ("勢至", "seishi"),
    ("大日", "dainichi"), ("不動", "fudo"), ("阿弥陀", "amida"), ("釈迦", "shaka"), ("薬師", "yakushi"),
    ("観音", "kannon"), ("観世音", "kannon"), ("地蔵", "jizo"), ("弥勒", "miroku"), ("愛染", "aizen"),
    ("毘沙門", "bishamon"), ("多聞天", "bishamon"), ("大黒天", "daikokuten"), ("歓喜天", "kangiten"), ("聖天", "kangiten"),
    ("鬼子母神", "kishimojin"), ("閻魔", "enma"),
]
