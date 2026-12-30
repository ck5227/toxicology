/* ToxWeb 離線快取：開過一次後，沒有網路也能查。
   網頁：先抓網路（3 秒內沒回應就用快取）；樣式與圖示：先用快取，背景更新。
   更新內容後不必改這個檔案；只有要強制清掉舊快取時才改 VERSION。 */
const VERSION = 'toxweb-v45';
const PRECACHE = [
  '/',
  '/acetaminophen/',
  '/aconitine/',
  '/amphetamine/',
  '/anticoagulants/',
  '/antidote/',
  '/botulism/',
  '/bupropion/',
  '/carbon-monoxide/',
  '/ccb-betablocker/',
  '/chlorfenapyr/',
  '/chlorfenapyr/en/',
  '/ciguatera/',
  '/cyanide/',
  '/digoxin/',
  '/ethylene-glycol/',
  '/glufosinate/',
  '/glyphosate/',
  '/h2s/',
  '/hydrofluoric-acid/',
  '/indoxacarb/',
  '/indoxacarb/en/',
  '/lithium/',
  '/local-anesthetics/',
  '/metformin/',
  '/methanol-og-ag/',
  '/methanol/',
  '/methemoglobinemia/',
  '/methotrexate/',
  '/nps/',
  '/opioids/',
  '/organophosphate/',
  '/paraquat/',
  '/phenytoin/',
  '/pyrethrin/',
  '/quetiapine/',
  '/referral/',
  '/salicylates/',
  '/sedative-hypnotics/',
  '/caustics/',
  '/ethanol/',
  '/iron/',
  '/mushrooms/',
  '/sulfonylureas/',
  '/tetrodotoxin/',
  '/amitraz/',
  '/avermectins/',
  '/bentazone/',
  '/butachlor/',
  '/chlorophenoxy/',
  '/fipronil/',
  '/lime-sulfur/',
  '/metaldehyde/',
  '/neonicotinoids/',
  '/phosphides/',
  '/tramadol/',
  '/baclofen/',
  '/gabapentinoids/',
  '/carbamazepine/',
  '/trazodone/',
  '/antihistamines/',
  '/nsaids/',
  '/levothyroxine/',
  '/isoniazid/',
  '/clonidine/',
  '/chloroquine/',
  '/caffeine/',
  '/clozapine/',
  '/lamotrigine/',
  '/venlafaxine/',
  '/acei/',
  '/levetiracetam/',
  '/mirtazapine/',
  '/topiramate/',
  '/loperamide/',
  '/ketamine/',
  '/mdma/',
  '/nitrous-oxide/',
  '/dxm/',
  '/ghb/',
  '/lsd-psilocybin/',
  '/poppers/',
  '/alcohol-withdrawal/',
  '/chs/',
  '/etomidate/',
  '/isopropanol/',
  '/hydrocarbons/',
  '/ammonia/',
  '/formaldehyde/',
  '/boric-acid/',
  '/hydrogen-peroxide/',
  '/simple-asphyxiants/',
  '/metal-fume-fever/',
  '/water-beads/',
  '/muscle-relaxants/',
  '/nitrogen-oxides/',
  '/sodium-azide/',
  '/rotenone/',
  '/mekp/',
  '/refrigerants/',
  '/dinitrophenol/',
  '/chloral-hydrate/',
  '/minoxidil/',
  '/potassium-permanganate/',
  '/cationic-detergents/',
  '/cyanoacrylate/',
  '/fungicides/',
  '/nail-remover/',
  '/fish-gallbladder/',
  '/chlorinated-solvents/',
  '/pepper-spray/',
  '/sglt2-inhibitors/',
  '/vitamin-a/',
  '/salt-poisoning/',
  '/magnesium/',
  '/bromate/',
  '/barium/',
  '/beta-agonists/',
  '/decongestants/',
  '/opioid-withdrawal/',
  '/caterpillar/',
  '/pokeweed-narcissus/',
  '/methylene-chloride/',
  '/pendimethalin/',
  '/cartap/',
  '/bromide/',
  '/glp1-overdose/',
  '/methylphenidate/',
  '/sodium-nitrite/',
  '/fumigants/',
  '/arsine/',
  '/vitamin-d/',
  '/toluene/',
  '/tcm-toxic-herbs/',
  '/phosgene/',
  '/phenol/',
  '/methyl-salicylate/',
  '/licorice/',
  '/jellyfish/',
  '/cyanogenic-plants/',
  '/cocaine/',
  '/chromium/',
  '/cholinesterase-inhibitors/',
  '/body-packing/',
  '/triphenyltin/',
  '/tmah/',
  '/smoke-inhalation/',
  '/plant-food-poisoning/',
  '/melatonin/',
  '/hazmat/',
  '/copper-sulfate/',
  '/chlorine/',
  '/cannabis/',
  '/betel-nut/',
  '/antidysrhythmics/',
  '/ppd/',
  '/2-chloroethanol/',
  '/colchicine/',
  '/castor-abrin/',
  '/datura/',
  '/hymenoptera/',
  '/scombroid/',
  '/alocasia/',
  '/starfruit/',
  '/bean-yam/',
  '/strychnine/',
  '/toad-venom/',
  '/podophyllotoxin/',
  '/gelsemium/',
  '/psp/',
  '/stonefish/',
  '/sea-urchin/',
  '/centipede/',
  '/fire-ant/',
  '/spider-bite/',
  '/paederus/',
  '/ginkgo-seed/',
  '/button-battery/',
  '/magnets/',
  '/laundry-pods/',
  '/essential-oils/',
  '/deet/',
  '/fluoride/',
  '/desiccants/',
  '/oral-contraceptives/',
  '/lead/',
  '/mercury/',
  '/arsenic/',
  '/thallium/',
  '/mothballs/',
  '/nicotine/',
  '/aristolochic-acid/',
  '/antipsychotics/',
  '/snakebite/',
  '/ecg-overdose/',
  '/antidote-table/',
  '/insulin/',
  '/sop/',
  '/ssri/',
  '/tca/',
  '/teach/',
  '/theophylline/',
  '/toxidrome/',
  '/valproic-acid/',
  '/assets/style.css',
  '/assets/mono.css',
  '/assets/dark.css',
  '/assets/forms.css',
  '/assets/favicon.svg',
  '/assets/apple-touch-icon.png',
  '/favicon.ico',
  '/assessment/'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c =>
    Promise.all(PRECACHE.map(u => c.add(new Request(u, { cache: 'reload' })).catch(() => null)))
  ).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))
  ).then(() => self.clients.claim()));
});

const fromNetwork = (req, ms) => new Promise((resolve, reject) => {
  const timer = setTimeout(() => reject(new Error('timeout')), ms);
  fetch(req).then(res => {
    clearTimeout(timer);
    if (res && res.ok) {
      const copy = res.clone();
      caches.open(VERSION).then(c => c.put(req, copy));
    }
    resolve(res);
  }, err => { clearTimeout(timer); reject(err); });
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;           // 外部網站（字型、PubMed 等）不處理
  if (/\/teacher-[0-9a-f]+\//.test(url.pathname)) return; // 教師版不快取
  const isPage = req.mode === 'navigate' || (req.headers.get('accept') || '').includes('text/html');
  if (isPage) {
    e.respondWith(
      fromNetwork(req, 3000).catch(() =>
        caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('/', { ignoreSearch: true }))
      )
    );
  } else {
    e.respondWith(
      caches.match(req, { ignoreSearch: true }).then(cached => {
        const net = fetch(req).then(res => {
          if (res && res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
          return res;
        }).catch(() => cached);
        return cached || net;
      })
    );
  }
});
