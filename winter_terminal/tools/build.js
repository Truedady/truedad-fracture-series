// Builds the winter terminal screen + one card per skin, renders PNGs with Playwright.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = __dirname;
const OUT = process.argv[2];
fs.mkdirSync(path.join(OUT, 'skins'), { recursive: true });
fs.mkdirSync(path.join(OUT, 'skins_clean'), { recursive: true });

const R = {
  blue:   { c: '#4b69ff', name: 'Армейское качество' },
  purple: { c: '#8847ff', name: 'Запрещённое' },
  pink:   { c: '#d32ce6', name: 'Засекреченное' },
  red:    { c: '#eb4b4b', name: 'Тайное' },
  gold:   { c: '#e4ae39', name: '★ Экстраординарное' },
};

const items = [
  ['m249', 'M249', 'Северное сияние', 'blue', 'Когда небо над тундрой горит зелёным — пулемёт поёт громче.'],
  ['m4a4', 'M4A4', 'Изморозь', 'blue', 'Мороз рисует свои узоры на всём, что слишком долго стоит без дела.'],
  ['ump45', 'UMP-45', 'Снегири', 'blue', 'Красногрудые гости на берёзовых ветках прилетают с первым снегом.'],
  ['sawedoff', 'Обрез', 'Гжель', 'blue', 'Синий фарфоровый узор — бабушкин сервиз, который лучше не трогать.'],
  ['fiveseven', 'Five-SeveN', 'Ёлочная игрушка', 'blue', 'Хрупкий снаружи, опасный внутри. Повесить на ёлку не получится.'],
  ['usps', 'USP-S', 'Умка', 'blue', 'Тихий, как белый медведь на льдине, и такой же беспощадный.'],
  ['bizon', 'ПП-19 «Бизон»', 'Метель', 'blue', 'В пургу его не видно. Слышно — тоже.'],
  ['deagle', 'Desert Eagle', 'Ледяной дракон', 'purple', 'Чешуя из вечного льда. Дыхание — минус пятьдесят.'],
  ['m4a1s', 'M4A1-S', 'Пряничный домик', 'purple', 'Сладкая глазурь и леденцовый глушитель. Не облизывать на морозе.'],
  ['mp7', 'MP7', 'Снежинка', 'purple', 'Не бывает двух одинаковых снежинок. И двух одинаковых промахов.'],
  ['galil', 'Автомат «Галиль»', 'Зимний лес', 'purple', 'Полная луна над тайгой — время, когда охотники выходят на тропу.'],
  ['mp9', 'MP9', 'Йети', 'pink', 'Его никто не видел. Те, кто видел, уже ничего не расскажут.'],
  ['ak47', 'AK-47', 'Полярный лис', 'pink', 'Песец спит под северным сиянием, но спит он очень чутко.'],
  ['p250', 'P250', 'Глинтвейн', 'pink', 'Апельсин, корица, бадьян — и немного пороха для согрева.'],
  ['p90', 'P90', 'Снеговик-бандит', 'pink', 'Морковка вместо носа, очки вместо совести.'],
  ['awp', 'AWP', 'Снежная королева', 'red', 'Один взгляд — и сердце превращается в лёд. Один выстрел — и раунд окончен.'],
  ['glock', 'Glock-18', 'Новогодний переполох', 'red', 'Салюты, конфетти и шапка Деда Мороза. Праздник — каждый раунд.'],
  ['gloves', '★ Спортивные перчатки', 'Северный олень', 'gold', 'Тёплые, как бабушкин свитер. Хват — как у профессионала.'],
];

const COLLECTION = 'Коллекция «Ледяная лапа»';
const file = (p) => 'file://' + path.join(ROOT, p);
const FONTS = `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;600&family=Noto+Sans:wght@400;600;700&family=Roboto+Condensed:wght@400;700&display=swap">`;

// Gold "★ Перчатки ★" mystery tile, winter edition
const goldTile = `
<svg viewBox="0 0 138 103" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="gbg" cx="50%" cy="45%" r="70%">
      <stop offset="0" stop-color="#f6d25e"/><stop offset=".55" stop-color="#c99a1e"/><stop offset="1" stop-color="#7a5a0c"/>
    </radialGradient>
    <radialGradient id="coin" cx="40%" cy="35%" r="70%">
      <stop offset="0" stop-color="#fff3b8"/><stop offset=".5" stop-color="#e6b43a"/><stop offset="1" stop-color="#a5760f"/>
    </radialGradient>
  </defs>
  <rect width="138" height="103" fill="url(#gbg)"/>
  <g fill="#fff6d0" opacity=".55">
    ${[[12,14],[124,18],[20,86],[118,84],[34,30],[106,32]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="1.4"/>`).join('')}
  </g>
  <!-- frost laurel: two arcs of ice leaves -->
  <g stroke="#fff4c4" stroke-width="1.2" fill="#fff0b0" opacity=".9">
    ${Array.from({length:7},(_,i)=>{const a=(200+i*20)*Math.PI/180;const x=69+33*Math.cos(a),y=52+33*Math.sin(a);return `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="5.5" ry="2.2" transform="rotate(${200+i*20+70} ${x.toFixed(1)} ${y.toFixed(1)})"/>`}).join('')}
    ${Array.from({length:7},(_,i)=>{const a=(-20-i*20)*Math.PI/180;const x=69+33*Math.cos(a),y=52-33*Math.sin(a);return `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="5.5" ry="2.2" transform="rotate(${20+i*20-70} ${x.toFixed(1)} ${y.toFixed(1)})"/>`}).join('')}
  </g>
  <circle cx="69" cy="50" r="24" fill="url(#coin)" stroke="#fff3c0" stroke-width="2"/>
  <circle cx="69" cy="50" r="19" fill="none" stroke="#a87a12" stroke-width="1" stroke-dasharray="2 2"/>
  <!-- snowflake behind ? -->
  <g stroke="#ffffff" stroke-width="1.3" opacity=".45" stroke-linecap="round">
    ${[0,60,120].map(r=>`<line x1="69" y1="33" x2="69" y2="67" transform="rotate(${r} 69 50)"/>`).join('')}
  </g>
  <text x="69" y="60" text-anchor="middle" font-family="Oswald" font-weight="600" font-size="30" fill="#fff8de" stroke="#8a620b" stroke-width="1.2">?</text>
</svg>`;

function tile(it) {
  const [id, w, s, r] = it;
  const img = id === 'gloves'
    ? goldTile
    : `<img src="${file('thumbs/' + id + '.png')}">`;
  const label = id === 'gloves'
    ? `<div class="w">&nbsp;</div><div class="s gold">★ Перчатки ★</div>`
    : `<div class="w">${w}</div><div class="s">${s}</div>`;
  return `<div class="tile"><div class="thumb">${img}</div><div class="bar" style="background:${R[r].c}"></div>${label}</div>`;
}

const terminalHTML = `<!doctype html><html><head><meta charset="utf-8">${FONTS}<style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:2000px;height:1123px;overflow:hidden;background:#101318;font-family:'Noto Sans',sans-serif;color:#fff;position:relative}
.scene{position:absolute;left:0;top:-150px;width:2000px;height:1116px;background:url('${file('gen/scene.png')}') center/cover}
.topshade{position:absolute;inset:0 0 auto 0;height:330px;background:linear-gradient(#0b0f18f2 0%,#0b0f18b0 45%,#0b0f1800 100%)}
.snow{position:absolute;inset:0 0 auto 0;height:660px;pointer-events:none}
.head{position:absolute;top:0;width:100%;height:200px;text-align:center;text-shadow:0 2px 8px #000a}
.head>*{position:absolute;left:0;right:0}
.head h1{top:52px;line-height:52px;font-family:'Oswald';font-weight:500;font-size:44px;letter-spacing:3.2px;color:#f2f6ff}
.head h2{top:109px;line-height:30px;font-weight:400;font-size:25px;color:#e6ecf5}
.head h2 b{font-weight:700;color:#fff}
.head p{top:150px;line-height:22px;font-size:19px;color:#d8dee8;display:flex;justify-content:center;align-items:center;gap:12px}
.head p i{display:inline-flex;width:22px;height:22px;border-radius:50%;background:#fff;color:#111;font-style:normal;font-weight:700;font-size:15px;align-items:center;justify-content:center}
.panel{position:absolute;left:0;right:0;top:668px;bottom:0;background:linear-gradient(#1a1f28f0 0%,#141820fa 12%,#11141a 100%)}
.bandtop{position:absolute;left:0;right:0;top:668px;height:50px;background:linear-gradient(90deg,#2a2f38cc,#353a44dd 50%,#2a2f38cc);border-top:1px solid #ffffff14}
.bandtop .t{position:absolute;left:0;right:0;top:12px;text-align:center;font-size:17.5px;color:#e4e8ef;letter-spacing:.2px}
.bandtop .r{position:absolute;right:82px;top:13px;font-family:'Roboto Condensed';font-weight:700;font-size:15.5px;letter-spacing:.6px;color:#fff}
.rule{position:absolute;left:66px;right:66px;top:718px;height:1px;background:#ffffff26}
.grid{position:absolute;left:78px;top:737px;display:grid;grid-template-columns:repeat(11,138px);column-gap:22px;row-gap:16px}
.tile{width:138px}
.thumb{width:138px;height:100px;overflow:hidden;background:linear-gradient(#8f939a,#5d6168);box-shadow:0 0 0 1px #00000040}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.bar{height:4px}
.w{font-family:'Roboto Condensed';font-weight:700;font-size:10.5px;margin-top:5px;color:#e9edf3;white-space:nowrap}
.s{font-family:'Roboto Condensed';font-size:10.5px;color:#aeb5bf;margin-top:1px;white-space:nowrap}
.s.gold{color:#e9edf3}
.rule2{position:absolute;left:496px;right:496px;top:1041px;height:1px;background:#ffffff26}
.price{position:absolute;left:513px;top:1068px;font-family:'Oswald';font-weight:500;font-size:22px;letter-spacing:.3px;display:flex;align-items:center;gap:14px}
.price svg{margin-top:2px}
.btn{position:absolute;left:1180px;top:1059px;width:236px;white-space:nowrap;height:48px;background:linear-gradient(#22b05f,#178a47);border-radius:2px;font-family:'Oswald';font-weight:500;font-size:19px;display:flex;align-items:center;justify-content:center;letter-spacing:.2px;box-shadow:0 0 18px #1fae5b55}
.close{position:absolute;left:1438px;top:1068px;font-family:'Oswald';font-weight:500;font-size:22px}
.frost{position:absolute;left:0;right:0;top:640px;height:40px;pointer-events:none;
  background:radial-gradient(ellipse at 10% 100%,#d9ecff22,transparent 60%),radial-gradient(ellipse at 90% 100%,#d9ecff22,transparent 60%)}
</style></head><body>
<div class="scene"></div>
<div class="topshade"></div>
<svg class="snow" viewBox="0 0 2000 660" width="2000" height="660">
${Array.from({length:120},(_,i)=>{const x=(i*977)%2000,y=(i*613)%640,r=0.8+((i*37)%10)/6,o=0.25+((i*53)%10)/18;return `<circle cx="${x}" cy="${y}" r="${r.toFixed(1)}" fill="#fff" opacity="${o.toFixed(2)}"/>`}).join('')}
</svg>
<div class="head">
  <h1>Активировать терминал</h1>
  <h2>Активировать <b>Неактивный терминал «Ледяная лапа»</b></h2>
  <p><i>i</i>Активированный терминал нельзя обменять или продать</p>
</div>
<div class="panel"></div>
<div class="frost"></div>
<div class="bandtop"><div class="t">В этом терминале можно приобрести один предмет. Вы получите несколько предложений по следующим предметам:</div><div class="r">ОСМОТРЕТЬ ПРЕДМЕТЫ</div></div>
<div class="rule"></div>
<div class="grid">${items.map(tile).join('')}</div>
<div class="rule2"></div>
<div class="price">МАКС. ЦЕНА: БЕЗ ОГРАНИЧЕНИЙ <svg width="18" height="12" viewBox="0 0 18 12"><path d="M2 2l7 7 7-7" stroke="#fff" stroke-width="2.6" fill="none"/></svg></div>
<div class="btn">АКТИВИРОВАТЬ ТЕРМИНАЛ</div>
<div class="close">ЗАКРЫТЬ</div>
</body></html>`;

function cardHTML(it) {
  const [id, w, s, r, flavor] = it;
  const rc = R[r].c;
  return `<!doctype html><html><head><meta charset="utf-8">${FONTS}<style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1600px;height:1000px;overflow:hidden;font-family:'Noto Sans',sans-serif;color:#fff;
 background:radial-gradient(ellipse at 50% 38%,#2c3442 0%,#171b23 60%,#0e1116 100%);position:relative}
.glow{position:absolute;left:50%;top:330px;width:1300px;height:520px;transform:translate(-50%,-50%);background:radial-gradient(ellipse,${rc}33,transparent 65%)}
.stage{position:absolute;left:80px;right:80px;top:70px;height:610px;border-radius:6px;overflow:hidden;box-shadow:0 20px 60px #0009, inset 0 0 0 1px #ffffff18}
.stage img{width:100%;height:100%;object-fit:cover;background:linear-gradient(#9a9ea5,#5f636a)}
.bar{position:absolute;left:80px;right:80px;top:680px;height:6px;background:${rc}}
.info{position:absolute;left:80px;right:80px;top:715px;display:flex;justify-content:space-between;align-items:flex-start}
.w{font-family:'Oswald';font-weight:500;font-size:30px;color:#cfd6e0;letter-spacing:.5px}
.s{font-family:'Oswald';font-weight:600;font-size:60px;line-height:1.1;margin-top:2px}
.rar{display:inline-block;margin-top:14px;padding:6px 14px;border-left:4px solid ${rc};background:${rc}22;font-size:20px;font-weight:600;color:#fff}
.right{text-align:right;max-width:640px}
.col{font-size:20px;color:#9aa6b6;letter-spacing:.3px}
.col b{color:#e6ecf5;font-weight:600}
.fl{font-size:22px;font-style:italic;color:#c9d2de;margin-top:22px;line-height:1.45}
.snow{position:absolute;inset:0;pointer-events:none}
</style></head><body>
<div class="glow"></div>
<svg class="snow" viewBox="0 0 1600 1000">${Array.from({length:70},(_,i)=>{const x=(i*733)%1600,y=(i*389)%1000,rr=0.8+((i*31)%10)/5;return `<circle cx="${x}" cy="${y}" r="${rr.toFixed(1)}" fill="#fff" opacity=".22"/>`}).join('')}</svg>
<div class="stage"><img src="${file('crops/' + id + '_cell.png')}"></div>
<div class="bar"></div>
<div class="info">
  <div><div class="w">${w}</div><div class="s">«${s}»</div><div class="rar">${R[r].name}</div></div>
  <div class="right"><div class="col">${COLLECTION}<br><b>Зимний терминал 2026</b></div><div class="fl">«${flavor}»</div></div>
</div>
</body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 2000, height: 1123 }, deviceScaleFactor: 1.5 });
  fs.writeFileSync(path.join(ROOT, 'terminal.html'), terminalHTML);
  await page.goto(file('terminal.html'), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(OUT, '00_Зимний_терминал_Ледяная_лапа.png') });

  const cp = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1.5 });
  let n = 1;
  for (const it of items) {
    fs.writeFileSync(path.join(ROOT, 'card.html'), cardHTML(it));
    await cp.goto(file('card.html'), { waitUntil: 'networkidle' });
    await cp.evaluate(() => document.fonts.ready);
    const nm = `${String(n).padStart(2, '0')}_${it[1].replace(/[★«»"\s]+/g, '_').replace(/^_|_$/g, '')}_${it[2].replace(/\s+/g, '_')}`;
    await cp.screenshot({ path: path.join(OUT, 'skins', nm + '.png') });
    fs.copyFileSync(path.join(ROOT, 'crops', it[0] + '_cell.png'), path.join(OUT, 'skins_clean', nm + '.png'));
    n++;
  }
  await browser.close();
})();
