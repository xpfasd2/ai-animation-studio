const FILMS = [
  {
    "id": "40",
    "zh": "星环夜航",
    "en": "Orbit at Night",
    "seconds": 5,
    "enPath": "../fantasy/en/40.mp4",
    "zhPath": "../fantasy/zh/40.mp4"
  },
  {
    "id": "41",
    "zh": "朱墨山水",
    "en": "Vermilion Peaks",
    "seconds": 5,
    "enPath": "../fantasy/en/41.mp4",
    "zhPath": "../fantasy/zh/41.mp4"
  },
  {
    "id": "42",
    "zh": "极光水晶",
    "en": "Aurora Crystals",
    "seconds": 5,
    "enPath": "../fantasy/en/42.mp4",
    "zhPath": "../fantasy/zh/42.mp4"
  },
  {
    "id": "43",
    "zh": "浮梦深海",
    "en": "Dreaming Deep",
    "seconds": 5,
    "enPath": "../fantasy/en/43.mp4",
    "zhPath": "../fantasy/zh/43.mp4"
  },
  {
    "id": "44",
    "zh": "几何奇境",
    "en": "Geometric Worlds",
    "seconds": 5,
    "enPath": "../fantasy/en/44.mp4",
    "zhPath": "../fantasy/zh/44.mp4"
  },
  {
    "id": "45",
    "zh": "鎏金时隙",
    "en": "Gilded Hours",
    "seconds": 5,
    "enPath": "../fantasy/en/45.mp4",
    "zhPath": "../fantasy/zh/45.mp4"
  },
  {
    "id": "46",
    "zh": "萤火菌森",
    "en": "Firefly Grove",
    "seconds": 5,
    "enPath": "../fantasy/en/46.mp4",
    "zhPath": "../fantasy/zh/46.mp4"
  },
  {
    "id": "47",
    "zh": "云鲸糖境",
    "en": "Cloudwhale Candy",
    "seconds": 5,
    "enPath": "../fantasy/en/47.mp4",
    "zhPath": "../fantasy/zh/47.mp4"
  },
  {
    "id": "48",
    "zh": "灰烬凤歌",
    "en": "Phoenix Rising",
    "seconds": 5,
    "enPath": "../fantasy/en/48.mp4",
    "zhPath": "../fantasy/zh/48.mp4"
  },
  {
    "id": "49",
    "zh": "彩窗圣域",
    "en": "Stained Glass Sky",
    "seconds": 5,
    "enPath": "../fantasy/en/49.mp4",
    "zhPath": "../fantasy/zh/49.mp4"
  },
  {
    "id": "50",
    "zh": "云端藏书阁",
    "en": "Cloud Library",
    "seconds": 5,
    "enPath": "../fantasy/en/50.mp4",
    "zhPath": "../fantasy/zh/50.mp4"
  },
  {
    "id": "51",
    "zh": "青花龙宫",
    "en": "Porcelain Palace",
    "seconds": 5,
    "enPath": "../fantasy/en/51.mp4",
    "zhPath": "../fantasy/zh/51.mp4"
  },
  {
    "id": "52",
    "zh": "霓虹电路",
    "en": "Neon Circuits",
    "seconds": 5,
    "enPath": "../fantasy/en/52.mp4",
    "zhPath": "../fantasy/zh/52.mp4"
  },
  {
    "id": "53",
    "zh": "沙海神殿",
    "en": "Temple of Sands",
    "seconds": 5,
    "enPath": "../fantasy/en/53.mp4",
    "zhPath": "../fantasy/zh/53.mp4"
  },
  {
    "id": "54",
    "zh": "折纸千鹤",
    "en": "Paper Cranes",
    "seconds": 5,
    "enPath": "../fantasy/en/54.mp4",
    "zhPath": "../fantasy/zh/54.mp4"
  },
  {
    "id": "55",
    "zh": "幽灵剧院",
    "en": "Ghost Theatre",
    "seconds": 5,
    "enPath": "../fantasy/en/55.mp4",
    "zhPath": "../fantasy/zh/55.mp4"
  },
  {
    "id": "56",
    "zh": "琥珀蜂巢",
    "en": "Amber Hive",
    "seconds": 5,
    "enPath": "../fantasy/en/56.mp4",
    "zhPath": "../fantasy/zh/56.mp4"
  },
  {
    "id": "57",
    "zh": "月下竹林",
    "en": "Moonlit Bamboo",
    "seconds": 5,
    "enPath": "../fantasy/en/57.mp4",
    "zhPath": "../fantasy/zh/57.mp4"
  },
  {
    "id": "58",
    "zh": "雷霆之巅",
    "en": "Thunder Peak",
    "seconds": 5,
    "enPath": "../fantasy/en/58.mp4",
    "zhPath": "../fantasy/zh/58.mp4"
  },
  {
    "id": "59",
    "zh": "孔雀花国",
    "en": "Peacock Garden",
    "seconds": 5,
    "enPath": "../fantasy/en/59.mp4",
    "zhPath": "../fantasy/zh/59.mp4"
  },
  {
    "id": "31",
    "zh": "月夜火柴人",
    "en": "Moonlit Sticks",
    "seconds": 36,
    "enPath": "../night/en/31.mp4",
    "zhPath": "../night/zh/31.mp4"
  },
  {
    "id": "32",
    "zh": "磷光雷达",
    "en": "Phosphor Radar",
    "seconds": 36,
    "enPath": "../night/en/32.mp4",
    "zhPath": "../night/zh/32.mp4"
  },
  {
    "id": "33",
    "zh": "朱金漆鲤",
    "en": "Gilded Koi",
    "seconds": 36,
    "enPath": "../night/en/33.mp4",
    "zhPath": "../night/zh/33.mp4"
  },
  {
    "id": "34",
    "zh": "粉雪绘本",
    "en": "Pastel Ascent",
    "seconds": 36,
    "enPath": "../night/en/34.mp4",
    "zhPath": "../night/zh/34.mp4"
  },
  {
    "id": "35",
    "zh": "铜版飞艇",
    "en": "Etched Airship",
    "seconds": 36,
    "enPath": "../night/en/35.mp4",
    "zhPath": "../night/zh/35.mp4"
  },
  {
    "id": "36",
    "zh": "航空海报",
    "en": "Air Rally",
    "seconds": 36,
    "enPath": "../night/en/36.mp4",
    "zhPath": "../night/zh/36.mp4"
  },
  {
    "id": "37",
    "zh": "透视飞鲼",
    "en": "X-Ray Manta",
    "seconds": 36,
    "enPath": "../night/en/37.mp4",
    "zhPath": "../night/zh/37.mp4"
  },
  {
    "id": "38",
    "zh": "新艺术花庭",
    "en": "Art Nouveau",
    "seconds": 36,
    "enPath": "../night/en/38.mp4",
    "zhPath": "../night/zh/38.mp4"
  },
  {
    "id": "39",
    "zh": "星盘列车",
    "en": "Astral Express",
    "seconds": 36,
    "enPath": "../night/en/39.mp4",
    "zhPath": "../night/zh/39.mp4"
  },
  {
    "id": "R2",
    "zh": "奔月混剪",
    "en": "Moonbound Reel",
    "seconds": 36,
    "enPath": "../night/en/reel.mp4",
    "zhPath": "../night/zh/reel.mp4"
  },
  {
    "id": "00",
    "zh": "海滩像素",
    "en": "Pixel Beach",
    "seconds": 30,
    "enPath": "../en/00.mp4",
    "zhPath": "../zh/00.mp4"
  },
  {
    "id": "01",
    "zh": "波普漫画",
    "en": "Pop Art",
    "seconds": 30,
    "enPath": "../en/01.mp4",
    "zhPath": "../zh/01.mp4"
  },
  {
    "id": "02",
    "zh": "水墨山水",
    "en": "Ink Wash",
    "seconds": 30,
    "enPath": "../en/02.mp4",
    "zhPath": "../zh/02.mp4"
  },
  {
    "id": "03",
    "zh": "粉笔黑板",
    "en": "Chalkboard",
    "seconds": 30,
    "enPath": "../en/03.mp4",
    "zhPath": "../zh/03.mp4"
  },
  {
    "id": "04",
    "zh": "工程蓝图",
    "en": "Blueprint",
    "seconds": 30,
    "enPath": "../en/04.mp4",
    "zhPath": "../zh/04.mp4"
  },
  {
    "id": "05",
    "zh": "赛博霓虹",
    "en": "Neon City",
    "seconds": 30,
    "enPath": "../en/05.mp4",
    "zhPath": "../zh/05.mp4"
  },
  {
    "id": "06",
    "zh": "瑞士平面",
    "en": "Swiss Grid",
    "seconds": 30,
    "enPath": "../en/06.mp4",
    "zhPath": "../zh/06.mp4"
  },
  {
    "id": "07",
    "zh": "立体剪纸",
    "en": "Cut Paper",
    "seconds": 30,
    "enPath": "../en/07.mp4",
    "zhPath": "../zh/07.mp4"
  },
  {
    "id": "08",
    "zh": "日系赛璐璐",
    "en": "Cel Animation",
    "seconds": 30,
    "enPath": "../en/08.mp4",
    "zhPath": "../zh/08.mp4"
  },
  {
    "id": "09",
    "zh": "金属光影",
    "en": "Liquid Metal",
    "seconds": 30,
    "enPath": "../en/09.mp4",
    "zhPath": "../zh/09.mp4"
  },
  {
    "id": "10",
    "zh": "博物图鉴",
    "en": "Field Guide",
    "seconds": 30,
    "enPath": "../en/10.mp4",
    "zhPath": "../zh/10.mp4"
  },
  {
    "id": "11",
    "zh": "雨巷侦探",
    "en": "Film Noir",
    "seconds": 30,
    "enPath": "../en/11.mp4",
    "zhPath": "../zh/11.mp4"
  },
  {
    "id": "12",
    "zh": "深海夜潜",
    "en": "Deep Dive",
    "seconds": 30,
    "enPath": "../en/12.mp4",
    "zhPath": "../zh/12.mp4"
  },
  {
    "id": "13",
    "zh": "西部日落",
    "en": "Western Sunset",
    "seconds": 30,
    "enPath": "../en/13.mp4",
    "zhPath": "../zh/13.mp4"
  },
  {
    "id": "14",
    "zh": "彩绘玻璃",
    "en": "Stained Glass",
    "seconds": 30,
    "enPath": "../en/14.mp4",
    "zhPath": "../zh/14.mp4"
  },
  {
    "id": "15",
    "zh": "蓝染刺绣",
    "en": "Indigo Stitch",
    "seconds": 30,
    "enPath": "../en/15.mp4",
    "zhPath": "../zh/15.mp4"
  },
  {
    "id": "16",
    "zh": "浮世绘浪",
    "en": "Woodblock Waves",
    "seconds": 30,
    "enPath": "../en/16.mp4",
    "zhPath": "../zh/16.mp4"
  },
  {
    "id": "17",
    "zh": "橡皮管乐队",
    "en": "Rubber Hose",
    "seconds": 30,
    "enPath": "../en/17.mp4",
    "zhPath": "../zh/17.mp4"
  },
  {
    "id": "18",
    "zh": "齿轮剧院",
    "en": "Clockwork Stage",
    "seconds": 30,
    "enPath": "../en/18.mp4",
    "zhPath": "../zh/18.mp4"
  },
  {
    "id": "19",
    "zh": "黏土猫屋",
    "en": "Clay Cat",
    "seconds": 30,
    "enPath": "../en/19.mp4",
    "zhPath": "../zh/19.mp4"
  },
  {
    "id": "20",
    "zh": "超现实梦游",
    "en": "Surreal Dream",
    "seconds": 30,
    "enPath": "../en/20.mp4",
    "zhPath": "../zh/20.mp4"
  },
  {
    "id": "21",
    "zh": "灯影奇谈",
    "en": "Shadow Play",
    "seconds": 30,
    "enPath": "../en/21.mp4",
    "zhPath": "../zh/21.mp4"
  },
  {
    "id": "22",
    "zh": "青花瓷境",
    "en": "Blue Porcelain",
    "seconds": 30,
    "enPath": "../en/22.mp4",
    "zhPath": "../zh/22.mp4"
  },
  {
    "id": "23",
    "zh": "敦煌飞天",
    "en": "Dunhuang",
    "seconds": 30,
    "enPath": "../en/23.mp4",
    "zhPath": "../zh/23.mp4"
  },
  {
    "id": "24",
    "zh": "掌机对战",
    "en": "Pocket Arcade",
    "seconds": 30,
    "enPath": "../en/24.mp4",
    "zhPath": "../zh/24.mp4"
  },
  {
    "id": "25",
    "zh": "故障电视",
    "en": "Analog TV",
    "seconds": 30,
    "enPath": "../en/25.mp4",
    "zhPath": "../zh/25.mp4"
  },
  {
    "id": "26",
    "zh": "等距工厂",
    "en": "Isometric Factory",
    "seconds": 30,
    "enPath": "../en/26.mp4",
    "zhPath": "../zh/26.mp4"
  },
  {
    "id": "27",
    "zh": "折纸极地",
    "en": "Polar Origami",
    "seconds": 30,
    "enPath": "../en/27.mp4",
    "zhPath": "../zh/27.mp4"
  },
  {
    "id": "28",
    "zh": "怪兽涂鸦",
    "en": "Monster Graffiti",
    "seconds": 30,
    "enPath": "../en/28.mp4",
    "zhPath": "../zh/28.mp4"
  },
  {
    "id": "29",
    "zh": "流沙幻境",
    "en": "Sand Art",
    "seconds": 30,
    "enPath": "../en/29.mp4",
    "zhPath": "../zh/29.mp4"
  },
  {
    "id": "30",
    "zh": "夜光菌林",
    "en": "Luminous Forest",
    "seconds": 30,
    "enPath": "../en/30.mp4",
    "zhPath": "../zh/30.mp4"
  },
  {
    "id": "R1",
    "zh": "科普混剪",
    "en": "Science Reel",
    "seconds": 30,
    "enPath": "../en/reel.mp4",
    "zhPath": "../zh/reel.mp4"
  },
  {
    "id": "moon",
    "zh": "月相观察",
    "en": "Moon Phases",
    "seconds": 9,
    "enPath": "../en/moon.mp4",
    "zhPath": "../zh/moon.mp4"
  },
  {
    "id": "shadow",
    "zh": "光与影",
    "en": "Light and Shadow",
    "seconds": 10,
    "enPath": "../en/shadow.mp4",
    "zhPath": "../zh/shadow.mp4"
  }
];
