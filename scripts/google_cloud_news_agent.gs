const SHEET_NAME = 'News Updates';
const SPREADSHEET_ID = '1ozlCW5Iyz-abcQj8omNjX1hOuu6LN93kt0VAukVZwQc';
const SECRET_TOKEN = 'maruf-news-agent-2026';
const RECENT_DAYS = 7;
const SOURCES_PER_RUN = 80;
const MAX_ROWS_PER_RUN = 800;
const SOURCE_CURSOR_KEY = 'SOURCE_CURSOR';

const PUBLISHER_SOURCES = [
  {
    "name": "Prothom Alo (bangladesh_top_10)",
    "domain": "prothomalo.com"
  },
  {
    "name": "The Daily Star (bangladesh_top_10)",
    "domain": "thedailystar.net"
  },
  {
    "name": "Dhaka Tribune (bangladesh_top_10)",
    "domain": "dhakatribune.com"
  },
  {
    "name": "bdnews24.com (bangladesh_top_10)",
    "domain": "bdnews24.com"
  },
  {
    "name": "New Age (bangladesh_top_10)",
    "domain": "newagebd.net"
  },
  {
    "name": "Jugantor (bangladesh_top_10)",
    "domain": "jugantor.com"
  },
  {
    "name": "The Daily Ittefaq (bangladesh_top_10)",
    "domain": "ittefaq.com.bd"
  },
  {
    "name": "Bangladesh Pratidin (bangladesh_top_10)",
    "domain": "bd-pratidin.com"
  },
  {
    "name": "Kaler Kantho (bangladesh_top_10)",
    "domain": "kalerkantho.com"
  },
  {
    "name": "Bangla Tribune (bangladesh_top_10)",
    "domain": "banglatribune.com"
  },
  {
    "name": "The New York Times (america_top_10)",
    "domain": "nytimes.com"
  },
  {
    "name": "CNN (america_top_10)",
    "domain": "cnn.com"
  },
  {
    "name": "Reuters (america_top_10)",
    "domain": "reuters.com"
  },
  {
    "name": "Associated Press (america_top_10)",
    "domain": "apnews.com"
  },
  {
    "name": "The Washington Post (america_top_10)",
    "domain": "washingtonpost.com"
  },
  {
    "name": "NPR (america_top_10)",
    "domain": "npr.org"
  },
  {
    "name": "NBC News (america_top_10)",
    "domain": "nbcnews.com"
  },
  {
    "name": "CBS News (america_top_10)",
    "domain": "cbsnews.com"
  },
  {
    "name": "ABC News (america_top_10)",
    "domain": "abcnews.go.com"
  },
  {
    "name": "Fox News (america_top_10)",
    "domain": "foxnews.com"
  },
  {
    "name": "BBC News (worldwide_200)",
    "domain": "bbc.com"
  },
  {
    "name": "Al Jazeera (worldwide_200)",
    "domain": "aljazeera.com"
  },
  {
    "name": "The Guardian (worldwide_200)",
    "domain": "theguardian.com"
  },
  {
    "name": "Financial Times (worldwide_200)",
    "domain": "ft.com"
  },
  {
    "name": "The Economist (worldwide_200)",
    "domain": "economist.com"
  },
  {
    "name": "Bloomberg (worldwide_200)",
    "domain": "bloomberg.com"
  },
  {
    "name": "CNBC (worldwide_200)",
    "domain": "cnbc.com"
  },
  {
    "name": "Politico (worldwide_200)",
    "domain": "politico.com"
  },
  {
    "name": "Axios (worldwide_200)",
    "domain": "axios.com"
  },
  {
    "name": "USA Today (worldwide_200)",
    "domain": "usatoday.com"
  },
  {
    "name": "The Wall Street Journal (worldwide_200)",
    "domain": "wsj.com"
  },
  {
    "name": "Los Angeles Times (worldwide_200)",
    "domain": "latimes.com"
  },
  {
    "name": "Chicago Tribune (worldwide_200)",
    "domain": "chicagotribune.com"
  },
  {
    "name": "The Boston Globe (worldwide_200)",
    "domain": "bostonglobe.com"
  },
  {
    "name": "The Atlantic (worldwide_200)",
    "domain": "theatlantic.com"
  },
  {
    "name": "Time (worldwide_200)",
    "domain": "time.com"
  },
  {
    "name": "Newsweek (worldwide_200)",
    "domain": "newsweek.com"
  },
  {
    "name": "The Hill (worldwide_200)",
    "domain": "thehill.com"
  },
  {
    "name": "Vox (worldwide_200)",
    "domain": "vox.com"
  },
  {
    "name": "HuffPost (worldwide_200)",
    "domain": "huffpost.com"
  },
  {
    "name": "BuzzFeed News (worldwide_200)",
    "domain": "buzzfeednews.com"
  },
  {
    "name": "ProPublica (worldwide_200)",
    "domain": "propublica.org"
  },
  {
    "name": "The Intercept (worldwide_200)",
    "domain": "theintercept.com"
  },
  {
    "name": "National Review (worldwide_200)",
    "domain": "nationalreview.com"
  },
  {
    "name": "Mother Jones (worldwide_200)",
    "domain": "motherjones.com"
  },
  {
    "name": "The Daily Beast (worldwide_200)",
    "domain": "thedailybeast.com"
  },
  {
    "name": "MarketWatch (worldwide_200)",
    "domain": "marketwatch.com"
  },
  {
    "name": "Fortune (worldwide_200)",
    "domain": "fortune.com"
  },
  {
    "name": "Forbes (worldwide_200)",
    "domain": "forbes.com"
  },
  {
    "name": "Business Insider (worldwide_200)",
    "domain": "businessinsider.com"
  },
  {
    "name": "Sky News (worldwide_200)",
    "domain": "news.sky.com"
  },
  {
    "name": "The Independent (worldwide_200)",
    "domain": "independent.co.uk"
  },
  {
    "name": "Daily Mail (worldwide_200)",
    "domain": "dailymail.co.uk"
  },
  {
    "name": "The Telegraph (worldwide_200)",
    "domain": "telegraph.co.uk"
  },
  {
    "name": "The Times (worldwide_200)",
    "domain": "thetimes.co.uk"
  },
  {
    "name": "Evening Standard (worldwide_200)",
    "domain": "standard.co.uk"
  },
  {
    "name": "Metro UK (worldwide_200)",
    "domain": "metro.co.uk"
  },
  {
    "name": "Mirror (worldwide_200)",
    "domain": "mirror.co.uk"
  },
  {
    "name": "The Sun (worldwide_200)",
    "domain": "thesun.co.uk"
  },
  {
    "name": "ITV News (worldwide_200)",
    "domain": "itv.com"
  },
  {
    "name": "Channel 4 News (worldwide_200)",
    "domain": "channel4.com"
  },
  {
    "name": "CBC News (worldwide_200)",
    "domain": "cbc.ca"
  },
  {
    "name": "CTV News (worldwide_200)",
    "domain": "ctvnews.ca"
  },
  {
    "name": "Global News Canada (worldwide_200)",
    "domain": "globalnews.ca"
  },
  {
    "name": "The Globe and Mail (worldwide_200)",
    "domain": "theglobeandmail.com"
  },
  {
    "name": "National Post (worldwide_200)",
    "domain": "nationalpost.com"
  },
  {
    "name": "Toronto Star (worldwide_200)",
    "domain": "thestar.com"
  },
  {
    "name": "La Presse (worldwide_200)",
    "domain": "lapresse.ca"
  },
  {
    "name": "Montreal Gazette (worldwide_200)",
    "domain": "montrealgazette.com"
  },
  {
    "name": "Sydney Morning Herald (worldwide_200)",
    "domain": "smh.com.au"
  },
  {
    "name": "The Age (worldwide_200)",
    "domain": "theage.com.au"
  },
  {
    "name": "ABC Australia (worldwide_200)",
    "domain": "abc.net.au"
  },
  {
    "name": "SBS News (worldwide_200)",
    "domain": "sbs.com.au"
  },
  {
    "name": "The Australian (worldwide_200)",
    "domain": "theaustralian.com.au"
  },
  {
    "name": "News.com.au (worldwide_200)",
    "domain": "news.com.au"
  },
  {
    "name": "RNZ (worldwide_200)",
    "domain": "rnz.co.nz"
  },
  {
    "name": "New Zealand Herald (worldwide_200)",
    "domain": "nzherald.co.nz"
  },
  {
    "name": "Stuff (worldwide_200)",
    "domain": "stuff.co.nz"
  },
  {
    "name": "The Irish Times (worldwide_200)",
    "domain": "irishtimes.com"
  },
  {
    "name": "Irish Independent (worldwide_200)",
    "domain": "independent.ie"
  },
  {
    "name": "France 24 (worldwide_200)",
    "domain": "france24.com"
  },
  {
    "name": "Le Monde (worldwide_200)",
    "domain": "lemonde.fr"
  },
  {
    "name": "Le Figaro (worldwide_200)",
    "domain": "lefigaro.fr"
  },
  {
    "name": "Liberation (worldwide_200)",
    "domain": "liberation.fr"
  },
  {
    "name": "Mediapart (worldwide_200)",
    "domain": "mediapart.fr"
  },
  {
    "name": "Deutsche Welle (worldwide_200)",
    "domain": "dw.com"
  },
  {
    "name": "Der Spiegel (worldwide_200)",
    "domain": "spiegel.de"
  },
  {
    "name": "Die Zeit (worldwide_200)",
    "domain": "zeit.de"
  },
  {
    "name": "Frankfurter Allgemeine (worldwide_200)",
    "domain": "faz.net"
  },
  {
    "name": "Sueddeutsche Zeitung (worldwide_200)",
    "domain": "sueddeutsche.de"
  },
  {
    "name": "Bild (worldwide_200)",
    "domain": "bild.de"
  },
  {
    "name": "Tagesschau (worldwide_200)",
    "domain": "tagesschau.de"
  },
  {
    "name": "El Pais (worldwide_200)",
    "domain": "elpais.com"
  },
  {
    "name": "El Mundo (worldwide_200)",
    "domain": "elmundo.es"
  },
  {
    "name": "ABC Spain (worldwide_200)",
    "domain": "abc.es"
  },
  {
    "name": "La Vanguardia (worldwide_200)",
    "domain": "lavanguardia.com"
  },
  {
    "name": "La Repubblica (worldwide_200)",
    "domain": "repubblica.it"
  },
  {
    "name": "Corriere della Sera (worldwide_200)",
    "domain": "corriere.it"
  },
  {
    "name": "La Stampa (worldwide_200)",
    "domain": "lastampa.it"
  },
  {
    "name": "Il Sole 24 Ore (worldwide_200)",
    "domain": "ilsole24ore.com"
  },
  {
    "name": "ANSA (worldwide_200)",
    "domain": "ansa.it"
  },
  {
    "name": "NOS (worldwide_200)",
    "domain": "nos.nl"
  },
  {
    "name": "NRC (worldwide_200)",
    "domain": "nrc.nl"
  },
  {
    "name": "De Telegraaf (worldwide_200)",
    "domain": "telegraaf.nl"
  },
  {
    "name": "NU.nl (worldwide_200)",
    "domain": "nu.nl"
  },
  {
    "name": "VRT News (worldwide_200)",
    "domain": "vrt.be"
  },
  {
    "name": "Le Soir (worldwide_200)",
    "domain": "lesoir.be"
  },
  {
    "name": "Swissinfo (worldwide_200)",
    "domain": "swissinfo.ch"
  },
  {
    "name": "Neue Zuercher Zeitung (worldwide_200)",
    "domain": "nzz.ch"
  },
  {
    "name": "Aftonbladet (worldwide_200)",
    "domain": "aftonbladet.se"
  },
  {
    "name": "Dagens Nyheter (worldwide_200)",
    "domain": "dn.se"
  },
  {
    "name": "SVT News (worldwide_200)",
    "domain": "svt.se"
  },
  {
    "name": "VG (worldwide_200)",
    "domain": "vg.no"
  },
  {
    "name": "NRK (worldwide_200)",
    "domain": "nrk.no"
  },
  {
    "name": "Aftenposten (worldwide_200)",
    "domain": "aftenposten.no"
  },
  {
    "name": "Helsingin Sanomat (worldwide_200)",
    "domain": "hs.fi"
  },
  {
    "name": "Yle (worldwide_200)",
    "domain": "yle.fi"
  },
  {
    "name": "Politiken (worldwide_200)",
    "domain": "politiken.dk"
  },
  {
    "name": "DR News (worldwide_200)",
    "domain": "dr.dk"
  },
  {
    "name": "The Local (worldwide_200)",
    "domain": "thelocal.com"
  },
  {
    "name": "Euronews (worldwide_200)",
    "domain": "euronews.com"
  },
  {
    "name": "EUobserver (worldwide_200)",
    "domain": "euobserver.com"
  },
  {
    "name": "Politico Europe (worldwide_200)",
    "domain": "politico.eu"
  },
  {
    "name": "TASS (worldwide_200)",
    "domain": "tass.com"
  },
  {
    "name": "Interfax (worldwide_200)",
    "domain": "interfax.com"
  },
  {
    "name": "The Moscow Times (worldwide_200)",
    "domain": "themoscowtimes.com"
  },
  {
    "name": "Pravda Ukraine (worldwide_200)",
    "domain": "pravda.com.ua"
  },
  {
    "name": "Kyiv Independent (worldwide_200)",
    "domain": "kyivindependent.com"
  },
  {
    "name": "Ukrinform (worldwide_200)",
    "domain": "ukrinform.net"
  },
  {
    "name": "Times of India (worldwide_200)",
    "domain": "timesofindia.indiatimes.com"
  },
  {
    "name": "The Hindu (worldwide_200)",
    "domain": "thehindu.com"
  },
  {
    "name": "Hindustan Times (worldwide_200)",
    "domain": "hindustantimes.com"
  },
  {
    "name": "Indian Express (worldwide_200)",
    "domain": "indianexpress.com"
  },
  {
    "name": "NDTV (worldwide_200)",
    "domain": "ndtv.com"
  },
  {
    "name": "India Today (worldwide_200)",
    "domain": "indiatoday.in"
  },
  {
    "name": "The Wire India (worldwide_200)",
    "domain": "thewire.in"
  },
  {
    "name": "Scroll.in (worldwide_200)",
    "domain": "scroll.in"
  },
  {
    "name": "Dawn (worldwide_200)",
    "domain": "dawn.com"
  },
  {
    "name": "The News International (worldwide_200)",
    "domain": "thenews.com.pk"
  },
  {
    "name": "Geo News (worldwide_200)",
    "domain": "geo.tv"
  },
  {
    "name": "ARY News (worldwide_200)",
    "domain": "arynews.tv"
  },
  {
    "name": "Kathmandu Post (worldwide_200)",
    "domain": "kathmandupost.com"
  },
  {
    "name": "The Himalayan Times (worldwide_200)",
    "domain": "thehimalayantimes.com"
  },
  {
    "name": "Daily Mirror Sri Lanka (worldwide_200)",
    "domain": "dailymirror.lk"
  },
  {
    "name": "Colombo Gazette (worldwide_200)",
    "domain": "colombogazette.com"
  },
  {
    "name": "The Straits Times (worldwide_200)",
    "domain": "straitstimes.com"
  },
  {
    "name": "Channel News Asia (worldwide_200)",
    "domain": "channelnewsasia.com"
  },
  {
    "name": "Today Online (worldwide_200)",
    "domain": "todayonline.com"
  },
  {
    "name": "South China Morning Post (worldwide_200)",
    "domain": "scmp.com"
  },
  {
    "name": "Hong Kong Free Press (worldwide_200)",
    "domain": "hongkongfp.com"
  },
  {
    "name": "Japan Times (worldwide_200)",
    "domain": "japantimes.co.jp"
  },
  {
    "name": "Asahi Shimbun (worldwide_200)",
    "domain": "asahi.com"
  },
  {
    "name": "Mainichi (worldwide_200)",
    "domain": "mainichi.jp"
  },
  {
    "name": "NHK (worldwide_200)",
    "domain": "nhk.or.jp"
  },
  {
    "name": "Kyodo News (worldwide_200)",
    "domain": "english.kyodonews.net"
  },
  {
    "name": "Korea Herald (worldwide_200)",
    "domain": "koreaherald.com"
  },
  {
    "name": "Korea Times (worldwide_200)",
    "domain": "koreatimes.co.kr"
  },
  {
    "name": "Yonhap News (worldwide_200)",
    "domain": "yna.co.kr"
  },
  {
    "name": "Taipei Times (worldwide_200)",
    "domain": "taipeitimes.com"
  },
  {
    "name": "Focus Taiwan (worldwide_200)",
    "domain": "focustaiwan.tw"
  },
  {
    "name": "Bangkok Post (worldwide_200)",
    "domain": "bangkokpost.com"
  },
  {
    "name": "The Nation Thailand (worldwide_200)",
    "domain": "nationthailand.com"
  },
  {
    "name": "Vietnam News (worldwide_200)",
    "domain": "vietnamnews.vn"
  },
  {
    "name": "VnExpress (worldwide_200)",
    "domain": "vnexpress.net"
  },
  {
    "name": "Jakarta Post (worldwide_200)",
    "domain": "thejakartapost.com"
  },
  {
    "name": "Kompas (worldwide_200)",
    "domain": "kompas.com"
  },
  {
    "name": "Tempo (worldwide_200)",
    "domain": "tempo.co"
  },
  {
    "name": "Philippine Daily Inquirer (worldwide_200)",
    "domain": "inquirer.net"
  },
  {
    "name": "Rappler (worldwide_200)",
    "domain": "rappler.com"
  },
  {
    "name": "ABS-CBN News (worldwide_200)",
    "domain": "abs-cbn.com"
  },
  {
    "name": "Philstar (worldwide_200)",
    "domain": "philstar.com"
  },
  {
    "name": "Malay Mail (worldwide_200)",
    "domain": "malaymail.com"
  },
  {
    "name": "The Star Malaysia (worldwide_200)",
    "domain": "thestar.com.my"
  },
  {
    "name": "Bernama (worldwide_200)",
    "domain": "bernama.com"
  },
  {
    "name": "Xinhua (worldwide_200)",
    "domain": "xinhuanet.com"
  },
  {
    "name": "China Daily (worldwide_200)",
    "domain": "chinadaily.com.cn"
  },
  {
    "name": "Global Times (worldwide_200)",
    "domain": "globaltimes.cn"
  },
  {
    "name": "People's Daily (worldwide_200)",
    "domain": "people.com.cn"
  },
  {
    "name": "Arab News (worldwide_200)",
    "domain": "arabnews.com"
  },
  {
    "name": "The National (worldwide_200)",
    "domain": "thenationalnews.com"
  },
  {
    "name": "Gulf News (worldwide_200)",
    "domain": "gulfnews.com"
  },
  {
    "name": "Khaleej Times (worldwide_200)",
    "domain": "khaleejtimes.com"
  },
  {
    "name": "Haaretz (worldwide_200)",
    "domain": "haaretz.com"
  },
  {
    "name": "Jerusalem Post (worldwide_200)",
    "domain": "jpost.com"
  },
  {
    "name": "Times of Israel (worldwide_200)",
    "domain": "timesofisrael.com"
  },
  {
    "name": "Anadolu Agency (worldwide_200)",
    "domain": "aa.com.tr"
  },
  {
    "name": "Daily Sabah (worldwide_200)",
    "domain": "dailysabah.com"
  },
  {
    "name": "Hurriyet Daily News (worldwide_200)",
    "domain": "hurriyetdailynews.com"
  },
  {
    "name": "TRT World (worldwide_200)",
    "domain": "trtworld.com"
  },
  {
    "name": "Tehran Times (worldwide_200)",
    "domain": "tehrantimes.com"
  },
  {
    "name": "Mehr News (worldwide_200)",
    "domain": "mehrnews.com"
  },
  {
    "name": "Egypt Independent (worldwide_200)",
    "domain": "egyptindependent.com"
  },
  {
    "name": "Ahram Online (worldwide_200)",
    "domain": "english.ahram.org.eg"
  },
  {
    "name": "Daily Maverick (worldwide_200)",
    "domain": "dailymaverick.co.za"
  },
  {
    "name": "News24 South Africa (worldwide_200)",
    "domain": "news24.com"
  },
  {
    "name": "Mail & Guardian (worldwide_200)",
    "domain": "mg.co.za"
  },
  {
    "name": "SABC News (worldwide_200)",
    "domain": "sabcnews.com"
  },
  {
    "name": "The East African (worldwide_200)",
    "domain": "theeastafrican.co.ke"
  },
  {
    "name": "Daily Nation (worldwide_200)",
    "domain": "nation.africa"
  },
  {
    "name": "The Standard Kenya (worldwide_200)",
    "domain": "standardmedia.co.ke"
  },
  {
    "name": "Premium Times (worldwide_200)",
    "domain": "premiumtimesng.com"
  },
  {
    "name": "The Punch (worldwide_200)",
    "domain": "punchng.com"
  },
  {
    "name": "Vanguard Nigeria (worldwide_200)",
    "domain": "vanguardngr.com"
  },
  {
    "name": "Daily Trust (worldwide_200)",
    "domain": "dailytrust.com"
  },
  {
    "name": "GhanaWeb (worldwide_200)",
    "domain": "ghanaweb.com"
  },
  {
    "name": "Graphic Online (worldwide_200)",
    "domain": "graphic.com.gh"
  },
  {
    "name": "The Herald Zimbabwe (worldwide_200)",
    "domain": "herald.co.zw"
  },
  {
    "name": "AllAfrica (worldwide_200)",
    "domain": "allafrica.com"
  },
  {
    "name": "Agencia Brasil (worldwide_200)",
    "domain": "agenciabrasil.ebc.com.br"
  },
  {
    "name": "Folha de S.Paulo (worldwide_200)",
    "domain": "folha.uol.com.br"
  },
  {
    "name": "O Globo (worldwide_200)",
    "domain": "oglobo.globo.com"
  },
  {
    "name": "Estadao (worldwide_200)",
    "domain": "estadao.com.br"
  },
  {
    "name": "Clarin (worldwide_200)",
    "domain": "clarin.com"
  },
  {
    "name": "La Nacion Argentina (worldwide_200)",
    "domain": "lanacion.com.ar"
  },
  {
    "name": "Buenos Aires Herald (worldwide_200)",
    "domain": "buenosairesherald.com"
  },
  {
    "name": "El Mercurio (worldwide_200)",
    "domain": "emol.com"
  },
  {
    "name": "La Tercera (worldwide_200)",
    "domain": "latercera.com"
  },
  {
    "name": "El Tiempo Colombia (worldwide_200)",
    "domain": "eltiempo.com"
  },
  {
    "name": "Semana (worldwide_200)",
    "domain": "semana.com"
  },
  {
    "name": "El Universal Mexico (worldwide_200)",
    "domain": "eluniversal.com.mx"
  }
];

function doPost(e) {
  const payload = JSON.parse(e.postData.contents);
  if (payload.token !== SECRET_TOKEN) {
    return ContentService.createTextOutput(JSON.stringify({ ok: false, error: 'Unauthorized token' })).setMimeType(ContentService.MimeType.JSON);
  }
  const inserted = appendItemsToSheet(payload.items || []);
  return ContentService.createTextOutput(JSON.stringify({ ok: true, inserted })).setMimeType(ContentService.MimeType.JSON);
}

function setupThirtyMinuteNewsTrigger() {
  ScriptApp.getProjectTriggers().forEach(trigger => {
    if (trigger.getHandlerFunction() === 'updateLatestNewsFromGoogle') {
      ScriptApp.deleteTrigger(trigger);
    }
  });
  ScriptApp.newTrigger('updateLatestNewsFromGoogle').timeBased().everyMinutes(30).create();
  updateLatestNewsFromGoogle();
}

function updateLatestNewsFromGoogle() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) return;
  try {
    const props = PropertiesService.getScriptProperties();
    let cursor = Number(props.getProperty(SOURCE_CURSOR_KEY) || '0');
    const existingUrls = loadExistingUrls();
    const fetchedAt = new Date().toISOString();
    const items = [];
    const failures = [];

    for (let offset = 0; offset < SOURCES_PER_RUN && items.length < MAX_ROWS_PER_RUN; offset++) {
      const index = (cursor + offset) % PUBLISHER_SOURCES.length;
      const source = PUBLISHER_SOURCES[index];
      try {
        const feedItems = fetchGoogleNewsForSource(source);
        feedItems.forEach(item => {
          if (items.length >= MAX_ROWS_PER_RUN) return;
          if (existingUrls.has(item.url)) return;
          existingUrls.add(item.url);
          const score = lightweightFakeScore(item.title + ' ' + item.summary);
          items.push({
            fetched_at: fetchedAt,
            published_at: item.published_at,
            source: source.name,
            title: item.title,
            summary: item.summary,
            url: item.url,
            predicted_label: score >= 0.65 ? 'review' : 'real',
            fake_probability: score
          });
        });
      } catch (err) {
        failures.push(source.name + ': ' + err.message);
      }
    }

    cursor = (cursor + SOURCES_PER_RUN) % PUBLISHER_SOURCES.length;
    props.setProperty(SOURCE_CURSOR_KEY, String(cursor));
    const inserted = appendItemsToSheet(items);
    writeRunLog(fetchedAt, inserted, cursor, failures);
  } finally {
    lock.releaseLock();
  }
}

function fetchGoogleNewsForSource(source) {
  const query = encodeURIComponent('site:' + source.domain + ' when:' + RECENT_DAYS + 'd');
  const url = 'https://news.google.com/rss/search?q=' + query + '&hl=en-US&gl=US&ceid=US:en';
  const response = UrlFetchApp.fetch(url, { muteHttpExceptions: true, followRedirects: true });
  if (response.getResponseCode() >= 400) throw new Error('HTTP ' + response.getResponseCode());
  const doc = XmlService.parse(response.getContentText());
  const root = doc.getRootElement();
  const channel = root.getChild('channel');
  if (!channel) return [];
  return channel.getChildren('item').map(item => {
    const title = textOf(item, 'title');
    const summary = stripHtml(textOf(item, 'description'));
    const link = textOf(item, 'link');
    const pubDate = textOf(item, 'pubDate');
    return { title, summary, url: link, published_at: pubDate ? new Date(pubDate).toISOString() : '' };
  }).filter(item => item.title && item.url);
}

function appendItemsToSheet(items) {
  const sheet = ensureNewsSheet();
  const existingUrls = loadExistingUrls();
  const rows = [];
  items.forEach(item => {
    if (!item.url || existingUrls.has(item.url)) return;
    existingUrls.add(item.url);
    rows.push([
      item.fetched_at || new Date().toISOString(),
      item.published_at || '',
      item.source || '',
      item.title || '',
      item.summary || '',
      item.url || '',
      item.predicted_label || '',
      item.fake_probability || ''
    ]);
  });
  if (rows.length) {
    sheet.getRange(sheet.getLastRow() + 1, 1, rows.length, 8).setValues(rows);
  }
  return rows.length;
}

function ensureNewsSheet() {
  const spreadsheet = SpreadsheetApp.openById(SPREADSHEET_ID);
  let sheet = spreadsheet.getSheetByName(SHEET_NAME);
  if (!sheet) sheet = spreadsheet.insertSheet(SHEET_NAME);
  const headers = ['Fetched At', 'Published At', 'Source', 'Title', 'Summary', 'URL', 'Predicted Label', 'Fake Probability'];
  if (sheet.getLastRow() === 0) sheet.appendRow(headers);
  return sheet;
}

function loadExistingUrls() {
  const sheet = ensureNewsSheet();
  const urls = new Set();
  if (sheet.getLastRow() > 1) {
    sheet.getRange(2, 6, sheet.getLastRow() - 1, 1).getValues().forEach(row => {
      if (row[0]) urls.add(row[0]);
    });
  }
  return urls;
}

function lightweightFakeScore(text) {
  const value = String(text || '').toLowerCase();
  const suspicious = ['unverified', 'secret', 'miracle', 'doctors do not want', 'share immediately', 'anonymous', 'forwarded', 'no evidence', 'conspiracy', 'viral claim', 'fake screenshot'];
  let score = 0.08;
  suspicious.forEach(term => { if (value.indexOf(term) !== -1) score += 0.14; });
  return Math.min(0.98, Math.round(score * 10000) / 10000);
}

function writeRunLog(fetchedAt, inserted, cursor, failures) {
  const spreadsheet = SpreadsheetApp.openById(SPREADSHEET_ID);
  let sheet = spreadsheet.getSheetByName('Agent Log');
  if (!sheet) sheet = spreadsheet.insertSheet('Agent Log');
  if (sheet.getLastRow() === 0) sheet.appendRow(['Run At', 'Inserted Rows', 'Next Cursor', 'Failures']);
  sheet.appendRow([fetchedAt, inserted, cursor, failures.slice(0, 10).join('
')]);
}

function textOf(element, childName) {
  const child = element.getChild(childName);
  return child ? child.getText() : '';
}

function stripHtml(value) {
  return String(value || '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
}
