/* Brand data for the direct-automation emulator (insta/index.html).
   Light Detailing: detailing studio in Minsk. "Classes" are body sizes, prices are the lowest "from" price
   per size, taken from web/data/pricing.json (classes B, C and E, demo values). */
window.BRAND = {
  name: 'Light Detailing',
  handle: 'lightdetailing',
  initials: 'LD',
  category: 'Детейлинг · оклейка плёнкой',
  city: 'Минск',
  address: 'Минск, ул. Щётовка 35',
  phone: '+375 29 397-98-99',
  phoneTel: '+375293979899',
  rating: '★ 5,0 · 32 отзыва в Google',
  // opening hours are unknown: open:0/close:24 keeps the emulator out of "night" mode
  hours: { text: 'по графику (часы уточняются)', open: 0, close: 24 },
  masters: ['мастер студии'],
  masterOnDuty: 'Мастер студии',
  currency: 'BYN',
  priceNote: 'Цены примерные, «от». Точно - после осмотра.',

  links: {
    booking: '../site/#calc',
    bot: '../bot/',
    back: '../'
  },

  classes: [
    { t: 'Седан / хэтчбек', short: 'Седан', keys: ['седан', 'хэтчбек', 'хетчбек', 'polo', 'поло', 'rio', 'vesta', 'octavia', 'emgrand', 's50'] },
    { t: 'Кроссовер', short: 'Кросс.', keys: ['кроссовер', 'x50', 'х50', 'belgee', 'белджи', 'coolray', 'jolion', 'tiggo', 'tiguan', 'sportage', 'джили'] },
    { t: 'Большой SUV', short: 'SUV', keys: ['большой', 'suv', 'внедорожник', 'monjaro', 'монжаро', 'lixiang', 'лисян', 'tank', 'танк', 'a8', 'а8', 'x7', 'prado', 'прадо', 'крузак', 'zeekr'] }
  ],

  // order matters: "зоны риска" must win over "полная"
  services: [
    { id: 'risk', name: 'Оклейка зон риска', short: 'Зоны риска', keys: ['зон риск', 'зоны риска', 'антигравий', 'капот'], p: [1000, 1200, 1700], dur: '1-2 дня' },
    { id: 'front', name: 'Оклейка передней части', short: 'Перед', keys: ['передн', 'перед машин', 'перед авто'], p: [1600, 1900, 2600], dur: '2-3 дня' },
    { id: 'full', name: 'Полная оклейка', short: 'Полная', keys: ['полн', 'весь кузов', 'целиком', 'всю машин'], p: [4800, 5500, 7800], dur: '5-7 дней' },
    { id: 'polish', name: 'Полировка + керамика', short: 'Полировка', keys: ['полиров', 'керамик'], p: [800, 900, 1250], dur: '2-3 дня' },
    { id: 'dryclean', name: 'Химчистка салона', short: 'Химчистка', keys: ['химчист', 'салон', 'чистк'], p: [280, 320, 450], dur: '1 день' },
    { id: 'antirain', name: 'Антидождь', short: 'Антидождь', keys: ['антидожд', 'стекл'], p: [60, 60, 60], dur: 'в день визита' }
  ],

  times: ['09:00', '10:00', '11:00', '12:00', '14:00', '16:00', '18:00'],

  quick: ['Сколько стоит оклейка зон риска?', 'Сколько по времени?', 'Где вы находитесь?', 'Как узнать, что с машиной?'],

  // extra intents, checked before the built-in ones
  intents: [
    { keys: ['по времени', 'сколько времени', 'долго', 'сколько дней', 'срок', 'как быстро'],
      html: '<p>Зоны риска - 1-2 дня, полная оклейка - 5-7 дней.</p><p>Точнее - по модели в калькуляторе.</p>',
      buttons: [{ t: 'Калькулятор на сайте', href: '../site/#calc', ext: true }] },
    { keys: ['что с машин', 'как узнать', 'фотоотчет', 'отчет', 'как там', 'на каком этапе'],
      html: '<p>Фото и видео каждого этапа приходят вам в Telegram.</p><p>Этап 1/5…5/5, вся история сохраняется.</p>',
      buttons: [{ t: 'Как это выглядит в боте', href: '../bot/', ext: true }] },
    { keys: ['доставк', 'забрать машин', 'привезти', 'эвакуатор'],
      html: '<p>Доставку машины организуем сами.</p><p>Детали уточнит мастер.</p>',
      buttons: [{ t: 'Записаться', href: '../site/#calc', ext: true }] }
  ],

  text: {
    priceAll: 'Цены «от» по размеру кузова 👇',
    priceDepends: ', точнее по модели',
    priceBook: 'Записать на осмотр?',
    hoursWho: 'Студия работает ',
    photosChip: 'Фото работ',
    photosIntro: 'Так выглядит фотоотчёт по этапам 👇',
    photosOutro: 'Такие фото придут и вам, на каждом этапе.',
    bookAsk: 'Что делаем с машиной?',
    clsAsk: 'Какая у вас машина?',
    clsLabel: 'Кузов',
    btnSite: 'Калькулятор на сайте',
    btnBot: 'Фотоотчёт в Telegram-боте',
    afterBook: 'Фото каждого этапа - в Telegram-боте.',
    commentAsk: 'Какая у вас машина?',
    leadsTitle: 'Заявок за день',
    onDuty: 'мастер на связи',
    confirmHello: ', здравствуйте!',
    pricePrefix: 'от ',
    clsLower: false,
    asideH1: '«Сколько стоит оклейка?» - ответ за 3 секунды',
    asideLead: 'Цена, срок и запись - без менеджера.',
    asideList: '<li><b>Цена</b> по размеру кузова сразу</li><li><b>Запись</b> прямо в переписке</li><li><b>Заявка</b> сразу у мастера</li>',
    asideHint: 'Нажмите «Смотреть сценарий». Демо, цены примерные.'
  },

  works: [
    { src: '../img/stage-1.jpg', tag: 'ЭТАП 1/5', cap: 'Приёмка и осмотр' },
    { src: '../img/stage-2.jpg', tag: 'ЭТАП 2/5', cap: 'Мойка и подготовка' },
    { src: '../img/stage-3.jpg', tag: 'ЭТАП 3/5', cap: 'Оклейка: фары и капот' },
    { src: '../img/stage-5.jpg', tag: 'ПОСЛЕ', cap: 'Готово, Belgee X50' }
  ],

  story: {
    img: '../img/stage-3.jpg',
    text: 'Зоны риска на Belgee X50 · фото каждого этапа клиенту',
    service: 'risk',
    reply: 'А на Монжаро сколько?',
    cls: 2
  },

  post: {
    img: '../img/stage-3b.jpg',
    caption: 'Клеим плёнку по зонам. Фото и видео каждого этапа - клиенту в Telegram.',
    likes: 87,
    comments: [{ u: 'andrei.geely', t: 'Аккуратно, спасибо за фотоотчёт' }],
    comment: 'цена?',
    service: 'risk'
  },

  demo: {
    start: '10:41',
    client: { name: 'Ирина', handle: 'irina.mnsk', initials: 'И', phone: '+375 29 615-48-20' }
  },

  // demo leads (invented, for the master tab)
  leads: [
    { name: 'Андрей', handle: 'andrei.by', initials: 'А', src: 'direct', time: '09:12', svc: 'risk', cls: 1, day: 1, at: '10:00',
      phone: '+375 29 703-11-58', status: 'new', quote: 'Новый X50, зоны риска на этой неделе можно?' },
    { name: 'Ольга', handle: 'olga.mnsk', initials: 'О', src: 'comment', time: '08:46', svc: 'polish', cls: 0,
      status: 'new', quote: 'цена?', note: 'Получила цены в директ, пока без записи' },
    { name: 'Сергей', handle: 'serg_monjaro', initials: 'С', src: 'story', time: '08:20', svc: 'full', cls: 2, day: 3, at: '09:00',
      phone: '+375 44 582-90-17', status: 'ok', quote: 'Монжаро целиком в плёнку, сколько?' }
  ]
};
