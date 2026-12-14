// Material colours in the 10 film worlds, expressed in sRGB.
const rows = [
  // enamel, undercoat, scarf, inlay, light, zenith, horizon, fog, key, rim
  '135554 1b2233 a2361e f5c05e ffb442 023d57 fccf79 67432c ffebc4 ffa732',
  'efeee4 10317f 0952ad 134d9a acebff 5896d4 e3ffff 91bfd5 f3fbff 71c3ff',
  '211949 0d1127 fd198e 20dcff 00ffee 120337 f92284 421272 9bc2ff ff088a',
  '116873 101934 9d250e ffca4a ffb82a 1f9d9f ff9c36 e79549 ffd577 ffa022',
  'c52218 351a26 f5b233 fff5da ffe38f e04117 ffe8b1 f7c290 ffe6c7 ff8b3b',
  '58269b 140d2e f87008 ffa625 ff9431 1b0350 ae39b4 41176e dba5ff fc51fa',
  'ffad16 471f0d ee5a09 ffe499 ffd623 78beaa ffec94 f5b242 fff6cf ffd340',
  '145043 0b2328 cc3c19 b8dc7b b6ff63 021531 2e987a 124a44 9edeed 7bff9c',
  '204270 091834 047da2 70deff 47e4ff 040b24 53689b 233359 d4ecff 55d5ff',
  '057062 0c1748 cf0655 ffc74b ffd952 342087 fa7aa4 762765 ffe0bb ff469e'
]
export function palette(style) {
  const [coat, dark, accent, trim, light, high, low, fog, key, rim] = rows[style - 1].split(' ').map(c =>
    '#' + c)
  return {
    coat,
    dark,
    accent,
    trim,
    light,
    high,
    low,
    fog,
    key,
    rim
  }
}
