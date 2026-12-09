// Caṅkam anthologies: shared facts about the tiṇais, and the list, poem and tiṇai pages.
(function () {
  const AKAM = [
    { id: 'kuṟiñci', ta: 'குறிஞ்சி', en: 'Kuṟiñci', land: 'Mountains', mood: 'Union', moodTa: 'புணர்தல்', time: 'Midnight',
      season: 'The cool season and early dew', god: 'Cēyōṉ (Murukaṉ)', flower: 'The kuṟiñci flower', color: 'var(--kurinci)', soft: '#E6E3F5' },
    { id: 'mullai', ta: 'முல்லை', en: 'Mullai', land: 'Forest and pasture', mood: 'Patient waiting', moodTa: 'இருத்தல்', time: 'Evening',
      season: 'The rainy season', god: 'Māyōṉ', flower: 'Jasmine (mullai)', color: 'var(--mullai)', soft: '#DDEFE0' },
    { id: 'marutam', ta: 'மருதம்', en: 'Marutam', land: 'Farmland', mood: 'Lovers’ quarrel', moodTa: 'ஊடல்', time: 'Dawn',
      season: 'All seasons', god: 'Vēntaṉ', flower: 'The marutam tree', color: 'var(--marutam)', soft: '#F4E8CF' },
    { id: 'neytal', ta: 'நெய்தல்', en: 'Neytal', land: 'Seashore', mood: 'Pining', moodTa: 'இரங்கல்', time: 'Sunset',
      season: 'All seasons', god: 'Varuṇaṉ', flower: 'The water lily (neytal)', color: 'var(--neytal)', soft: '#DCEAF4' },
    { id: 'pālai', ta: 'பாலை', en: 'Pālai', land: 'Parched land', mood: 'Separation', moodTa: 'பிரிதல்', time: 'Midday',
      season: 'Summer and the late dew', god: 'Koṟṟavai', flower: 'The pālai tree', color: 'var(--palai)', soft: '#F6DAD5' },
  ];
  const TEXTS = {
    kuruntokai: { title: 'Kuṟuntokai', ta: 'குறுந்தொகை', kind: 'akam',
      about: 'Short poems of love, four to eight lines each. Every poem is set in one of five landscapes, its tiṇai, and the colophon says who is speaking.' },
    kalittokai: { title: 'Kalittokai', ta: 'கலித்தொகை', kind: 'akam', meter: 'kalippā',
      about: 'A hundred and fifty love poems in kalippā, the dramatic meter: many are dialogues, with the speakers trading lines. After an invocation, five sections follow, one for each tiṇai; tradition gives each section to one poet. The lines are longer and the poems are built in parts joined by short linking words.' },
    narrinai: { title: 'Naṟṟiṇai', ta: 'நற்றிணை', kind: 'akam',
      about: 'Poems of love, eight to thirteen lines each, between Kuṟuntokai\'s short poems and Akanāṉūṟu\'s long ones. Each has its tiṇai and a note on who is speaking and when. The tiṇai labels were added by the anthology\'s editors.' },
    ainkurunuru: { title: 'Aiṅkuṟunūṟu', ta: 'ஐங்குறுநூறு', kind: 'akam',
      about: 'Five hundred very short love poems, three to six lines each, in five hundreds, one for each tiṇai and each by one poet, and in tens, each ten with its own title. Two poems are lost.' },
    akananuru: { title: 'Akanāṉūṟu', ta: 'அகநானூறு', kind: 'akam',
      about: 'The long love poems, thirteen to thirty-one lines each. The numbering sets the tiṇai: odd numbers are pālai, numbers ending in 2 and 8 kuṟiñci, 4 mullai, 6 marutam and 0 neytal. Each has its speaker and poet.' },
    paripatal: { title: 'Paripāṭal', ta: 'பரிபாடல்', kind: 'puram', meter: 'paripāṭal', col: 'Sung to',
      about: 'Songs to Tirumāl and Cevvēḷ (Murukaṉ) and on the river Vaiyai at Madurai, made to be sung: each names its poet, the musician who set it and its paṇ (melodic mode). Of seventy songs, twenty-two survive.' },
    patirruppattu: { title: 'Patiṟṟuppattu', ta: 'பதிற்றுப்பத்து', kind: 'puram',
      about: 'Ten tens of poems in praise of the Cēra kings, each ten by one poet for one king. The first and last tens are lost, so 80 poems survive, numbered 11 to 90. Each poem\'s colophon gives it a title, taken from a striking phrase in it, with its theme, meter and rhythm.' },
    pattuppattu: { title: 'Pattuppāṭṭu', ta: 'பத்துப்பாட்டு', kind: 'puram', long: true, col: 'Length',
      about: 'The Ten Songs: ten long poems, from 103 to 782 lines. Five are guides (āṟṟuppaṭai), in which a bard who has been rewarded sends another to the same patron, describing the road and the lands on the way; the others describe a city, a war camp in winter, a love in the hills and a king\'s country. Each poem is read here one section at a time.' },
    naladiyar: { title: 'Nālaṭiyār', ta: 'நாலடியார்', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Four hundred quatrains on virtue, wealth and love, in forty chapters of ten, traditionally ascribed to Jain monks." },
    nanmanikkatikai: { title: 'Nāṉmaṇikkaṭikai', ta: 'நான்மணிக்கடிகை', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Verses by Viḷampinākaṉār, each setting four things side by side: four gems on one string." },
    inna_narpatu: { title: 'Iṉṉā nāṟpatu', ta: 'இன்னா நாற்பது', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Forty verses by Kapilar, each naming four things that are painful (iṉṉā)." },
    iniyavai_narpatu: { title: 'Iṉiyavai nāṟpatu', ta: 'இனியவை நாற்பது', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Forty verses by Pūtañcēntaṉār, each naming things that are sweet (iṉiyavai)." },
    kar_narpatu: { title: 'Kār nāṟpatu', ta: 'கார் நாற்பது', kind: 'akam', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Forty love poems of the rainy season, in the mullai tiṇai: the heroine waits for the hero, who promised to come back with the rains." },
    kalavali_narpatu: { title: 'Kaḷavaḻi nāṟpatu', ta: 'களவழி நாற்பது', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Verses by Poykaiyār on the field after a battle; tradition places it after a Cōḻa victory over a Cēra king." },
    aintinai_aimpatu: { title: 'Aintiṇai aimpatu', ta: 'ஐந்திணை ஐம்பது', kind: 'akam', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Fifty love poems, ten for each of the five tiṇais." },
    aintinai_elupatu: { title: 'Aintiṇai eḻupatu', ta: 'ஐந்திணை எழுபது', kind: 'akam', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Seventy love poems across the five tiṇais; a few are lost." },
    tinaimoli_aimpatu: { title: 'Tiṇaimoḻi aimpatu', ta: 'திணைமொழி ஐம்பது', kind: 'akam', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Fifty love poems, ten for each of the five tiṇais." },
    tinaimalai: { title: 'Tiṇaimālai nūṟṟaimpatu', ta: 'திணைமாலை நூற்றைம்பது', kind: 'akam', kk: true, meter: 'veṇpā', col: 'Length',
      about: "A hundred and fifty love poems across the five tiṇais." },
    kainnilai: { title: 'Kainnilai', ta: 'கைந்நிலை', kind: 'akam', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Sixty love poems, twelve for each tiṇai; parts of several are lost." },
    tirikatukam: { title: 'Tirikaṭukam', ta: 'திரிகடுகம்', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "A hundred verses by Nallātaṉār, each naming three things that heal, like the three spices of the medicine trikaṭukam." },
    acarakkovai: { title: 'Ācārakkōvai', ta: 'ஆசாரக் கோவை', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "A hundred verses by Peruvāyiṉ Muḷḷiyār on right conduct in daily life, in several kinds of veṇpā." },
    palamoli: { title: 'Paḻamoḻi nāṉūṟu', ta: 'பழமொழி நானூறு', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Four hundred verses by Muṉṟuṟai Araiyaṉār, each closing on a proverb." },
    sirupanchamulam: { title: 'Ciṟupañcamūlam', ta: 'சிறுபஞ்ச மூலம்', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Verses by Kāriyācāṉ, each naming five things, like the five roots of the medicine of that name." },
    mudumoli_kanchi: { title: 'Mutumoḻikkāñci', ta: 'முதுமொழிக் காஞ்சி', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "A hundred one-line sayings by Maturaik Kūṭalūr Kiḻār, in ten tens." },
    elati: { title: 'Elāti', ta: 'ஏலாதி', kind: 'neeti', kk: true, meter: 'veṇpā', col: 'Length',
      about: "Verses by Kaṇimētāviyār, each naming six things, like the six spices of the medicine elāti." },
    manimekalai: { title: 'Maṇimēkalai', ta: 'மணிமேகலை', kind: 'epic', long: true, epic: true, part: 'kātai', col: 'Length',
      about: 'Cīttalaic Cāttaṉār\'s epic, the sequel to Cilappatikāram: Maṇimēkalai, daughter of Kōvalaṉ and Mātavi, turns from the life of a dancer to the Buddha\'s teaching. A prologue (patikam) and thirty kātais, all in āciriyam, read here one section at a time.' },
    tiruvacakam: { title: 'Tiruvācakam', ta: 'திருவாசகம்', kind: 'epic', long: true, epic: true, part: 'patikam', col: 'Length',
      about: 'Māṇikkavācakar\'s hymns to Śiva: fifty-one patikams in many meters, from the long āciriyam of Civapurāṇam to the morning songs of Tiruvempāvai and Tiruppaḷḷiyeḻucci. Each patikam is read here a few verses at a time.' },
    villibharatam: { title: 'Villi Bhāratam', ta: 'வில்லி பாரதம்', kind: 'epic', long: true, epic: true, part: 'sarukkam', col: 'Length',
      about: 'Villiputtūrār\'s Tamil Mahābhārata, in viruttam verses: from the Kuru line to the eighteenth day of the war, in forty-six sarukkams after a preface (pāyiram). Each sarukkam is read here five verses at a time.' },
    tiruppavai: { title: 'Tiruppāvai', ta: 'திருப்பாவை', kind: 'neeti', kk: true, group: 'Nālāyira Divya Prabandham · Āṇṭāḷ', meter: 'kalippā', col: 'Length',
      about: 'Āṇṭāḷ\'s thirty songs of the Mārkaḻi vow: the girls of the cowherd village wake one another before dawn to bathe and go to Kṛṣṇa. Pāsurams 474–503 of the Nālāyira Divya Prabandham, one to a page.' },
    tiruvempavai: { title: 'Tiruvempāvai', ta: 'திருவெம்பாவை', kind: 'neeti', kk: true, group: 'Tiruvācakam, patikam 7 · Māṇikkavācakar', meter: 'kalippā', col: 'Length',
      about: 'Māṇikkavācakar\'s twenty songs of the Mārkaḻi vow, sung at Tiruvaṇṇāmalai: girls wake one another before dawn to bathe and praise Śiva. The seventh patikam of Tiruvācakam, one verse to a page.' },
    bharatiyar: { title: 'Bhāratiyār', ta: 'பாரதியார் பாடல்கள்', kind: 'songs', meter: 'song', col: 'Length',
      about: 'A hundred songs of Subramania Bharati (1882–1921): his songs of the nation, Kaṇṇaṉ pāṭṭu, and devotional songs. Modern Tamil, made to be sung; his works were made public property in 1949.' },
    cilappatikaram: { title: 'Cilappatikāram', ta: 'சிலப்பதிகாரம்', kind: 'epic', long: true, epic: true, col: 'Length',
      about: 'The epic of the anklet, by Iḷaṅkō Aṭikaḷ: the story of Kaṇṇaki and Kōvalaṉ, told in thirty kātais (cantos) across three books named for the three kingdoms\' cities, Pukār, Maturai and Vañci, after a prologue (patikam). Most kātais are in āciriyam; some are song cycles, with veṇpās and prose passages between. Each kātai is read here one section at a time.' },
    purananuru: { title: 'Puṟanāṉūṟu', ta: 'புறநானூறு', kind: 'puram',
      about: 'Four hundred poems of the outer world: kings and patrons, war and its cost, giving, grief and conduct. The colophon gives each poem its tiṇai and its theme (tuṟai).' },
  };
  const tinai = (id) => AKAM.find((t) => t.id === id);
  // Credit as Project Madurai asks; the full header pages are on /sources.
  const CREDIT = {
    kuruntokai: 'Tamil text: Project Madurai etext of Kuṟuntokai (pm0110). Etext preparation: Dr. K. Kalyanasundaram, Lausanne, Switzerland. Proofreading: Ms. Sarala Sandirasegarane, Kanpur, India. © Project Madurai.',
    narrinai: 'Tamil text: Project Madurai etext of Naṟṟiṇai (pm0296). Etext, notes and proofreading: N. D. LogaSundaram and Ms. Selvanayagi, Chennai. Bare etext: Dr. K. Kalyanasundaram, Lausanne, Switzerland. © Project Madurai.',
    ainkurunuru: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Aiṅkuṟunūṟu.',
    akananuru: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Akanāṉūṟu.',
    kalittokai: 'Tamil text: Project Madurai etext of Kalittokai (pmuni0221), from the romanized etext of Dr. Thomas Malten and colleagues, Institute of Indology and Tamil Studies, University of Cologne. Proofreading: R. Rajendran, Cincinnati. Web version: Dr. K. Kalyanasundaram, Lausanne. © Project Madurai.',
    paripatal: 'Tamil text: Project Madurai etext of Paripāṭal (pmuni0087). Etext preparation: Ganesh Mohan, Chennai. Proofreading: Ms. Sarala Sandirasegarane, Kanpur. Web version: Dr. K. Kalyanasundaram, Lausanne. © Project Madurai.',
    patirruppattu: 'Tamil text: Project Madurai etext of Patiṟṟuppattu (pmuni0038). Text input: Sivalingam Ramalingam, Helsinki. Proofreading and word separation: Periannan Chandrasekaran, Atlanta. © Project Madurai.',
    naladiyar: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Nālaṭiyār.',
    nanmanikkatikai: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Nāṉmaṇikkaṭikai.',
    inna_narpatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Iṉṉā nāṟpatu.',
    iniyavai_narpatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Iṉiyavai nāṟpatu.',
    kar_narpatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Kār nāṟpatu.',
    kalavali_narpatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Kaḷavaḻi nāṟpatu.',
    aintinai_aimpatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Aintiṇai aimpatu.',
    aintinai_elupatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Aintiṇai eḻupatu.',
    tinaimoli_aimpatu: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Tiṇaimoḻi aimpatu.',
    tinaimalai: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Tiṇaimālai nūṟṟaimpatu.',
    kainnilai: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Kainnilai.',
    tirikatukam: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Tirikaṭukam.',
    acarakkovai: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Ācārakkōvai.',
    palamoli: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Paḻamoḻi nāṉūṟu.',
    sirupanchamulam: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Ciṟupañcamūlam.',
    mudumoli_kanchi: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Mutumoḻikkāñci.',
    elati: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Elāti.',
    manimekalai: 'Tamil text: Project Madurai etext of Maṇimēkalai (pmuni0141). © Project Madurai.',
    tiruvacakam: 'Tamil text: Project Madurai etexts of Tiruvācakam (pmuni0003_01, pmuni0003_02). © Project Madurai.',
    villibharatam: 'Tamil text: Tamil Virtual Academy (tamilvu.org) digital library, Villi Bhāratam.',
    tiruppavai: 'Tamil text: Project Madurai etext of the Nālāyira Divya Prabandham (pmuni0005_02). © Project Madurai.',
    tiruvempavai: 'Tamil text: Project Madurai etexts of Tiruvācakam (pmuni0003_01). © Project Madurai.',
    bharatiyar: 'Tamil text: Project Madurai etexts of Bharati\'s songs (pmuni0012_01, pmuni0012_02, pmuni0049). © Project Madurai.',
    cilappatikaram: 'Tamil text: Project Madurai etexts of Cilappatikāram (pmuni0046, pmuni0111_01, pmuni0111_02). © Project Madurai.',
    pattuppattu: 'Tamil text: Project Madurai etexts of the ten poems. Etext preparation: staff and students of K.A.P. Viswanatham Higher Secondary School, Tiruchirappalli. Proofreading: Ms. Sarala Sandirasegarane, Kanpur. Web version: Dr. K. Kalyanasundaram, Lausanne. Mullaippāṭṭu from U. Vē. Cāminātaiyar\'s edition (pmuni0488), from a scan provided by the Digital Library of India. © Project Madurai.',
    purananuru: 'Tamil text: Project Madurai etext of Puṟanāṉūṟu (pm0057). Etext preparation: staff and students of K.A.P. Viswanatham Higher Secondary School, Tiruchirappalli. Web version: Dr. K. Kalyanasundaram. © Project Madurai.',
  };
  const credit = (slug, p) => (p && p.source)
    ? '<p class="pm-credit">' + Th.esc(p.source.note) + ' <a href="/sources#' + p.source.code + '">Full credits</a></p>'
    : '<p class="pm-credit">' + CREDIT[slug] + ' <a href="/sources#' + ({ kuruntokai: 'pm0110', purananuru: 'pm0057', narrinai: 'pm0296', ainkurunuru: 'tvu', akananuru: 'tvu', patirruppattu: 'pmuni0038', kalittokai: 'pmuni0221', paripatal: 'pmuni0087', pattuppattu: 'pattuppattu', cilappatikaram: 'cilappatikaram', manimekalai: 'manimekalai', tiruvacakam: 'tiruvacakam', villibharatam: 'tvu', bharatiyar: 'bharatiyar', tiruppavai: 'tiruppavai', tiruvempavai: 'tiruvacakam', naladiyar: 'tvu', nanmanikkatikai: 'tvu', inna_narpatu: 'tvu', iniyavai_narpatu: 'tvu', kar_narpatu: 'tvu', kalavali_narpatu: 'tvu', aintinai_aimpatu: 'tvu', aintinai_elupatu: 'tvu', tinaimoli_aimpatu: 'tvu', tinaimalai: 'tvu', kainnilai: 'tvu', tirikatukam: 'tvu', acarakkovai: 'tvu', palamoli: 'tvu', sirupanchamulam: 'tvu', mudumoli_kanchi: 'tvu', elati: 'tvu' })[slug] + '">Full credits</a></p>';
  const esc = (s) => Th.esc(s == null ? '' : String(s));
  // a chip citing the Tolkāppiyam: chapter (iyal, 1–27) and sūtra, as /grammar numbers them
  const IYAL = { 19: 'Akattiṇaiyiyal', 20: 'Puṟattiṇaiyiyal', 26: 'Ceyyuḷiyal' };
  const cite = (i, n, upto, what) => '<a class="cite" href="/grammar?i=' + i + '#s' + n + '"><b>Tolkāppiyam</b> ' + IYAL[i] + ' ' + n + (upto ? '–' + upto : '') + (what ? ' · ' + what : '') + '</a>';
  function meterCite(p) {
    const m = (p.scan.meter || '').toLowerCase();
    const out = [];
    if (/veṇpā|venpa/.test(m)) out.push(cite(26, 78, 0, 'veṇpā'));
    else if (/kali|koccaka/.test(m)) out.push(cite(26, 79, 0, 'kali, the tuḷḷal rhythm'));
    else if (/āciriy|akaval/.test(m) || p.text === 'kuruntokai' || p.text === 'narrinai' || p.text === 'akananuru' || p.text === 'ainkurunuru' || p.text === 'purananuru' || p.text === 'patirruppattu' || p.text === 'pattuppattu') out.push(cite(26, 77, 0, 'akaval, the rhythm of āciriyam'));
    if (/vañci/.test(m)) out.push(cite(26, 80, 0, 'vañci, the tūṅkal rhythm'));
    return out.length ? '<p style="display:flex;gap:8px;flex-wrap:wrap;margin-top:14px">' + out.join('') + '</p>' : '';
  }

  function chip(id, taName) {
    const t = tinai(id);
    if (t) return '<span class="tchip" style="background:' + t.soft + ';color:' + t.color + '">' + t.en + '</span>';
    return id ? '<span class="tchip">' + esc(id[0].toUpperCase() + id.slice(1)) + '</span>' : '<span class="muted small">not given</span>';
  }

  // ---- list page: /anthology?t=kuruntokai
  async function list() {
    const q = new URLSearchParams(location.search), slug = TEXTS[q.get('t')] ? q.get('t') : 'kuruntokai', T = TEXTS[slug];
    document.title = T.title + ' · Thamizh.ai';
    Th.meta(T.title + ': all its poems with tiṇai, poet and speaker, translations and recitation.');
    Th.crumbs('<a href="/library">Library</a> › <strong>' + T.title + '</strong>');
    const head = document.getElementById('head');
    head.innerHTML = '<div style="flex:1 1 480px"><h1 lang="ta" style="font-size:clamp(34px,5vw,48px)">' + T.ta + '</h1>' +
      '<p style="font-size:20px;font-weight:600;margin-top:4px">' + T.title + '</p><p class="lead" style="margin-top:10px">' + T.about + '</p></div>' +
      (T.kind === 'akam' ? '<a class="btn ghost" href="/tinai">What is a tiṇai?</a>' : '') + '<div style="flex:1 1 100%">' + credit(slug) + '</div>';
    const idx = await Th.json('/data/' + slug + '/index.json');
    let cur = q.get('tinai') || 'all';
    const counts = {};
    const key = (p) => (T.epic ? p.kantam : T.kind === 'songs' ? p.section : T.kk && T.kind !== 'akam' ? p.chapter : p.tinai) || '';
    idx.poems.forEach((p) => { counts[key(p)] = (counts[key(p)] || 0) + 1; });
    const ids = T.kind === 'akam' ? AKAM.map((t) => t.id) : T.epic || T.kind === 'songs' ? Object.keys(counts).filter((k) => k)
      : T.kk ? (Object.keys(counts).filter((k) => k).length <= 12 ? Object.keys(counts).filter((k) => k) : [])
      : Object.keys(counts).filter((k) => k && counts[k] >= 3).sort((a, b) => counts[b] - counts[a]);
    const filters = document.getElementById('filters');
    const label = (id) => (tinai(id) ? '<span lang="ta">' + tinai(id).ta + '</span> ' + tinai(id).en : esc(id[0].toUpperCase() + id.slice(1)));
    const draw = () => {
      filters.innerHTML = ['all'].concat(ids).map((id) => '<button type="button" class="filter" data-id="' + esc(id) + '" aria-pressed="' + (id === cur) + '"' +
        (tinai(id) ? ' style="--c:' + tinai(id).color + '"' : '') + '>' + (id === 'all' ? 'All ' + idx.count : label(id) + ' <span class="muted">' + counts[id] + '</span>') + '</button>').join('');
      const rows = idx.poems.filter((p) => cur === 'all' || key(p) === cur);
      document.getElementById('rows').innerHTML =
        '<div class="prow hd" aria-hidden="true"><span>' + (T.epic ? { kātai: 'Kātai', patikam: 'Patikam', sarukkam: 'Sarukkam' }[T.part || 'kātai'] : T.kind === 'songs' ? 'Song' : 'Poem') + '</span><span>' + (T.long ? 'Title' : 'First line') + '</span><span>' + (T.epic ? 'English' : 'Poet') + '</span><span>' + (T.epic ? 'Book' : T.kind === 'songs' ? 'Section' : T.kk && T.kind !== 'akam' ? 'Chapter' : 'Tiṇai') + '</span><span>' + (T.kind === 'akam' ? 'Speaker' : T.col || 'Theme (tuṟai)') + '</span></div>' +
        rows.map((p) => '<a class="prow" href="/poem?t=' + slug + '&n=' + p.n + '"><span class="num">' + p.n + '</span><span lang="ta" class="first">' + esc(p.title_ta || p.first) + '</span>' +
          '<span class="muted">' + esc(T.epic ? p.title : p.poet) + '</span><span' + (T.epic ? ' class="muted small"' : '') + '>' + (T.epic ? esc(p.kantam || '') : T.kind === 'songs' ? '<span class="small">' + esc((p.section || '').split(' (')[0]) + '</span>' : T.kk && T.kind !== 'akam' ? '<span lang="ta" class="small">' + esc(p.chapter || '') + '</span>' : chip(p.tinai)) + '</span><span class="muted">' + esc(T.kind === 'akam' ? p.speaker : p.turai) + '</span></a>').join('');
    };
    filters.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-id]');
      if (!b) return;
      cur = b.dataset.id;
      const u = new URL(location.href);
      if (cur === 'all') u.searchParams.delete('tinai'); else u.searchParams.set('tinai', cur);
      history.replaceState(null, '', u);
      draw();
    });
    draw();
  }

  // ---- poem page: /poem?t=kuruntokai&n=3
  async function poem() {
    const q = new URLSearchParams(location.search), slug = TEXTS[q.get('t')] ? q.get('t') : 'kuruntokai', T = TEXTS[slug];
    const pn = parseInt(q.get('n') || '1', 10), sn = parseInt(q.get('s') || '1', 10);
    const n = T.long ? pn * 100 + sn : pn;
    const part = (x) => (T.epic ? (x === 0 ? (slug === 'villibharatam' ? 'the pāyiram' : 'the patikam') : (T.part || 'kātai') + ' ' + x) : 'poem ' + x);     // a long poem is read a section at a time: unit n × 100 + s
    let p;
    try { p = await Th.json('/data/' + slug + '/' + n + '.json'); } catch (e) {
      document.getElementById('poem').innerHTML = '<p class="pending">There is no ' + (T.long ? 'section ' + sn + ' of ' + part(pn) : 'poem ' + n) + ' in ' + T.title + ' here.</p>'; return;
    }
    const idx = await Th.json('/data/' + slug + '/index.json');
    const href = (x, s) => '/poem?t=' + slug + '&n=' + x + (T.long ? '&s=' + s : '');
    let prev, next, name = T.title + ' ' + n;
    if (T.long) {
      const secs = p.poem.sections, pos = idx.poems.findIndex((x) => x.n === pn);
      const pp = idx.poems[pos - 1], np = idx.poems[pos + 1];
      prev = sn > 1 ? { href: href(pn, sn - 1), label: 'Previous section' } : pp ? { href: href(pp.n, pp.sections.length), label: (T.epic ? 'Previous ' + (T.part || 'kātai') + ', ' : 'Previous poem, ') + pp.title } : null;
      next = sn < secs.length ? { href: href(pn, sn + 1), label: 'Next section, ' + secs[sn].title } : np ? { href: href(np.n, 1), label: (T.epic ? 'Next ' + (T.part || 'kātai') + ', ' : 'Next poem, ') + np.title } : null;
      name = p.poem.title + ' · ' + p.title;
      Th.crumbs('<a href="/library">Library</a> › <a href="/anthology?t=' + slug + '">' + T.title + '</a> › <strong>' + esc(p.poem.title) + '</strong>');
    } else {
      const pos = idx.poems.findIndex((x) => x.n === n);
      const a = idx.poems[pos - 1], b = idx.poems[pos + 1];
      prev = a ? { href: href(a.n), label: 'Previous poem, ' + a.n } : null;
      next = b ? { href: href(b.n), label: 'Next poem, ' + b.n } : null;
      Th.crumbs('<a href="/library">Library</a> › <a href="/anthology?t=' + slug + '">' + T.title + '</a> › <strong>' + n + '</strong>');
    }
    document.title = name + ' · Thamizh.ai';
    const c = p.colophon, ai = p.ai || {};
    try { reviewed = (await Th.json('/data/reviewed.json'))[slug] || { t: {}, w: {} }; } catch (e) { reviewed = { t: {}, w: {} }; }
    cur = { slug: slug, n: n, p: p };   // for a long poem n is the section's unit
    const rvt = reviewed.t[String(n)];
    Th.meta(name + (c.poet_tr ? ', by ' + c.poet_tr : '') + ': ' + p.lines.slice(0, 2).join(' ') + ' … Word by word, with translation and recitation.');
    document.getElementById('poem').innerHTML =
      '<section class="layer dark"><div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center">' +
      '<p class="eyebrow">' + (T.epic ? T.title + ' · ' + esc(p.poem.title) : T.long ? T.title + ' ' + pn + ' · ' + esc(p.poem.title) : T.title + ' ' + n) + (c.poet_tr ? ' · ' + esc(c.poet_tr) : '') + '</p>' +
      '<div class="pager">' + (prev ? '<a href="' + prev.href + '" aria-label="' + esc(prev.label) + '">‹</a>' : '') +
      (next ? '<a href="' + next.href + '" aria-label="' + esc(next.label) + '">›</a>' : '') + '</div></div>' +
      (T.long ? sections(p, href) : '') +
      '<div lang="ta" id="recited" style="font-family:var(--ta);font-size:clamp(20px,2.4vw,25px);line-height:1.75;font-weight:600">' + (window.ThListen ? ThListen.wrap(p.lines) : p.lines.map(esc).join('<br>')) + '</div>' +
      (p.timing ? '<div id="listen"></div>' : '') +
      (p.sync ? '<div class="nowword" id="nowword" aria-live="off"><span class="muted">Press play: each word\'s meaning shows here as it is read.</span></div>' : '') +
      '<p style="color:#BDBDB8;font-style:italic;font-size:15px">' + p.tr.map(esc).join('<br>') + '</p>' +
      (rvt ? '<p class="meaning" style="font-size:20px;font-weight:500">' + esc(rvt.t) + '</p><p class="small" style="color:#8FD19E;margin-top:8px">Reviewed translation · suggested by ' + esc(rvt.by) + '</p>'
        : ai.translation ? '<p class="meaning" style="font-size:20px;font-weight:500">' + esc(ai.translation) + '</p><div class="approvebar" id="approve"></div>'
        : '<p class="pending">The AI translation is being prepared.</p>') +
      (ai.translation || rvt ? '<button type="button" class="linkbtn" id="tbtn" style="color:#F4F1EA;margin-top:10px">Suggest a better translation</button><div id="tform"></div>' : '') +
      (T.long && next ? '<div><a class="secnext" href="' + next.href + '">' + esc(next.label) + ' →</a></div>' : '') + '</section>' +
      '<div role="tablist" class="tabs" aria-label="More on this poem">' +
      ['Words', 'Meter · ' + (T.meter || 'āciriyappā'), 'In today\'s Tamil', 'Explanation'].map((l, i) => '<button type="button" role="tab" id="tab' + i + '" aria-controls="pane' + i + '" aria-selected="' + (i === 0) + '">' + l + '</button>').join('') + '</div>' +
      '<div class="layer">' + [words(p), meter(p), modern(p), explain(p)].map((h, i) => '<div role="tabpanel" id="pane' + i + '" aria-labelledby="tab' + i + '"' + (i ? ' hidden' : '') + '>' + h + '</div>').join('') + '</div>';
    if (window.ThListen && document.getElementById('wplay')) {
      const btn = document.getElementById('wplay');
      let stop = null;
      btn.onclick = () => {
        if (stop) { stop(); return; }
        const cards = [...document.querySelectorAll('#pane0 .word[data-w]')];
        btn.textContent = '■ Stop';
        stop = ThListen.sayWords(cards.map((c) => c.dataset.w), cards, () => { stop = null; btn.textContent = '▶ Play word by word'; });
      };
      document.getElementById('pane0').addEventListener('click', (e) => {
        const b = e.target.closest('.say');
        if (!b) return;
        if (stop) stop();
        ThListen.sayWord(b.dataset.say, b.closest('.word'));
      });
    }
    if (ai.translation && !rvt) Th.approve(document.getElementById('approve'), slug + '-' + n);
    const TABS = ['Words', 'Meter', 'In today\'s Tamil', 'Explanation'];
    const show = (b) => {
      document.querySelectorAll('.tabs [role=tab]').forEach((x) => x.setAttribute('aria-selected', String(x === b)));
      document.querySelectorAll('[role=tabpanel]').forEach((x) => { x.hidden = x.id !== b.getAttribute('aria-controls'); });
    };
    document.querySelector('.tabs').addEventListener('click', (e) => {
      const b = e.target.closest('[role=tab]');
      if (b) show(b);
    });
    // The tab bar stays at the top while you scroll; each tab ends with the tabs before and after it.
    document.querySelectorAll('[role=tabpanel]').forEach((pane, i) => {
      const nav = document.createElement('nav');
      nav.className = 'stepnav';
      nav.setAttribute('aria-label', 'Tabs');
      nav.innerHTML = (i > 0 ? '<button type="button" data-go="' + (i - 1) + '">← ' + TABS[i - 1] + '</button>' : '<span></span>') +
        (i < 3 ? '<button type="button" data-go="' + (i + 1) + '">' + TABS[i + 1] + ' →</button>' : '');
      nav.addEventListener('click', (e) => {
        const b = e.target.closest('[data-go]');
        if (!b) return;
        show(document.getElementById('tab' + b.dataset.go));
        document.querySelector('.tabs').scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
      pane.appendChild(nav);
    });

    document.getElementById('side').innerHTML = side(slug, T, p);
    if (p.timing && window.ThListen) {
      const box = document.getElementById('recited');
      const now = document.getElementById('nowword');
      let last = -2;
      ThListen.bar(document.getElementById('listen'), n, (t) => {
        const cur = ThListen.paint(box, p.timing, t);
        if (!now || cur === last) return;
        last = cur;
        const g = cur >= 0 && p.sync ? p.sync[cur] : null;
        if (g && g.length) now.innerHTML = g.map((x) => '<span class="nw"><b lang="ta">' + esc(x[0]) + '</b> ' + esc(x[1] || '') + '</span>').join('');
      }, Th.AUDIO + slug + '/');
    }
  }

  // a long poem's sections: a strip with one segment per section, as wide as its lines
  function sections(p, href) {
    const P = p.poem;
    return '<h1 lang="ta" style="font-size:clamp(26px,3.4vw,34px);margin:6px 0 0;color:#fff">' + esc(P.title_ta) + '</h1>' +
      '<p style="color:#BDBDB8;margin:2px 0 14px">' + esc(P.title) + ' · ' + P.lines + ' lines · ' + P.sections.length + ' sections</p>' +
      '<nav class="secstrip" aria-label="Sections of the ' + (TEXTS[p.text] && TEXTS[p.text].part || 'poem') + '">' + P.sections.map((x) =>
        '<a href="' + href(P.n, x.s) + '" style="flex:' + (x.end - x.start + 1) + '"' + (x.s === p.s ? ' aria-current="page"' : '') +
        ' title="' + x.s + '. ' + esc(x.title) + ' (lines ' + x.start + '–' + x.end + ')"><span>' + x.s + '</span></a>').join('') + '</nav>' +
      '<p style="margin:12px 0 4px;font-size:18px;font-weight:600;color:#fff">' + p.s + ' · ' + esc(p.title) + '</p>' +
      '<p class="small" style="color:#BDBDB8;margin-bottom:10px">Lines ' + p.start + '–' + (p.start + p.lines.length - 1) + ' · section ' + p.s + ' of ' + P.sections.length + '</p>';
  }

  // ---- reader suggestions: each opens a pull request on GitHub (api/suggest.js); merged ones come back in reviewed.json
  let reviewed = { t: {}, w: {} }, cur = null;
  const wkey = (li, j) => li * 100 + j;
  function wordInfo(p, li, j) {
    const w = p.ai.lines[li].words[j], rv = reviewed.w[p.n + '-' + wkey(li, j)];
    return rv && rv.surface === w.surface ? { surface: w.surface, parts: rv.parts, gloss: rv.gloss, by: rv.by } : w;
  }

  function words(p) {
    const ai = p.ai;
    if (!ai || !ai.lines) return '<p class="pending">Word splits and glosses are being prepared.</p>';
    const audio = !!(window.ThListen && ThListen.wordsReady);
    return (audio ? '<div class="wordsbar" style="margin-bottom:12px"><span class="small muted">Tap a word to hear it, or hear them all in turn.</span><button type="button" class="btn" id="wplay">▶ Play word by word</button></div>' : '') +
      ai.lines.map((ln, i) => {
      const trs = (p.tr[i] || '').split(' ');
      const tr = trs.length === ln.words.length ? trs : [];
      return '<div style="margin-bottom:14px"><p class="small muted" style="font-weight:600;margin-bottom:6px">Line ' + (i + (p.start || 1)) +
        (ln.as_printed ? ' · kept as printed; the word separation did not check out' : '') + '</p><div class="words">' +
        ln.words.map((w0, j) => {
          const w = wordInfo(p, i, j);
          const say = audio && w0.surface !== '…' ? '<button type="button" class="say" data-say="' + esc(w0.surface) + '" aria-label="Hear this word"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a10 10 0 0 1 0 14"/></svg></button>' : '';
          return '<div class="word"' + (say ? ' data-w="' + esc(w0.surface) + '"' : '') + '><span class="ta" lang="ta">' + esc(w.surface) + '</span>' + say + (tr[j] ? '<span class="tr">' + esc(tr[j]) + '</span>' : '') +
            (w.parts && w.parts.length > 1 ? '<span class="small muted" lang="ta" style="font-family:var(--ta-ui)">' + w.parts.map((x) => esc(x.text)).join(' + ') + '</span>' : '') +
            '<span>' + (w.gloss ? esc(w.gloss) : '<span class="muted">—</span>') + '</span>' +
            (w.by ? '<span class="reviewed">Reviewed · suggested by ' + esc(w.by) + '</span>' : '') +
            '<button type="button" class="fix" data-li="' + i + '" data-j="' + j + '">Suggest a fix</button></div>';
        }).join('') + '</div><div class="wordform" data-li="' + i + '"></div></div>';
    }).join('') +
      '<p class="small muted">Words separated and glossed by AI (' + esc(ai.model) + '). A split is shown only where its parts join back to the word by the joining rules. Spot a mistake? Use Suggest a fix on the word.</p>';
  }

  const ABOUT = '<div class="row2"><input name="name" maxlength="80" placeholder="Name to credit if accepted" autocomplete="name">' +
    '<input name="email" type="email" maxlength="254" placeholder="Email, never shown" autocomplete="email"></div>' +
    '<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">';
  const ACTIONS = '<div class="actions"><button type="submit" class="btn">Send for review</button><button type="button" class="linkbtn" data-cancel>Cancel</button></div>' +
    '<p class="hint">Reviewed in public on GitHub before anything changes. Your email is never published.</p><p class="msg" role="status"></p>';

  async function send(form, body) {
    const msg = form.querySelector('.msg'), btn = form.querySelector('button[type=submit]');
    btn.disabled = true; msg.className = 'msg'; msg.textContent = 'Sending…';
    try {
      const r = await fetch('/api/suggest', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({ text: cur.slug, n: cur.n, name: form.name.value, email: form.email.value, website: form.website.value }, body)) });
      const j = await r.json().catch(() => null);
      if (!j || !j.ok) throw new Error((j && j.error) || 'We couldn\'t send that. Please try again.');
      msg.className = 'msg ok'; msg.textContent = 'Thank you. Your suggestion will be reviewed before it appears.';
      form.querySelectorAll('input, textarea, button[type=submit]').forEach((x) => (x.disabled = true));
      form.querySelector('[data-cancel]').textContent = 'Close';
    } catch (err) { msg.className = 'msg err'; msg.textContent = err.message; btn.disabled = false; }
  }

  function translationForm() {
    const box = document.getElementById('tform');
    const rv = reviewed.t[String(cur.n)], now = rv ? rv.t : ((cur.p.ai || {}).translation || '');
    box.innerHTML = '<form class="sug" novalidate><label for="st">Your translation</label>' +
      '<textarea id="st" name="t" rows="6" maxlength="1500">' + esc(now) + '</textarea>' +
      '<label for="sn">Why? (optional)</label><input id="sn" name="note" maxlength="600" placeholder="What does the current one miss?">' + ABOUT + ACTIONS + '</form>';
    const f = box.querySelector('form');
    f.querySelector('textarea').focus();
    f.querySelector('[data-cancel]').onclick = () => { box.innerHTML = ''; };
    f.onsubmit = (e) => {
      e.preventDefault();
      const msg = f.querySelector('.msg'), t = f.t.value.trim();
      if (t.length < 15) { msg.className = 'msg err'; msg.textContent = 'Write the full translation you suggest.'; return; }
      if (t === now) { msg.className = 'msg err'; msg.textContent = 'That\'s the same as the current translation. Edit it first.'; return; }
      send(f, { kind: 'translation', t: t, note: f.note.value, current: now });
    };
  }

  function wordForm(li, j) {
    const p = cur.p, w = wordInfo(p, li, j), surface = w.surface;
    const g = w.parts && w.parts.length ? w : { parts: [{ text: surface, lemma: '', gloss: w.gloss || '' }], gloss: w.gloss || '' };
    document.querySelectorAll('.wordform').forEach((x) => { x.innerHTML = ''; });
    const box = document.querySelector('.wordform[data-li="' + li + '"]');
    const partRow = (x) => '<div class="part"><input lang="ta" aria-label="Part" value="' + esc(x.text) + '"><input lang="ta" aria-label="Root word" value="' + esc(x.lemma || '') + '">' +
      '<input class="g" aria-label="Meaning of this part" value="' + esc(x.gloss || '') + '"><button type="button" class="x" aria-label="Remove this part">×</button></div>';
    box.innerHTML = '<form class="sug" novalidate style="margin-top:12px"><p style="font-size:15px">Correcting <b lang="ta" style="font-family:var(--ta-ui);font-size:18px">' + esc(surface) + '</b> in line ' + (li + 1) + '. Change what is wrong and leave the rest.</p>' +
      '<div class="part hd" aria-hidden="true"><span>Part</span><span>Root word</span><span>Meaning</span><span></span></div>' +
      '<div class="parts">' + g.parts.map(partRow).join('') + '</div>' +
      '<div><button type="button" class="linkbtn" data-add>+ Add a part</button></div>' +
      '<div class="joincheck" role="status" aria-live="polite"></div>' +
      '<p class="hint">The check uses the same joining rules as the meter scan. You can still send a split that doesn\'t join; the reviewer sees the warning.</p>' +
      '<label for="wg">Meaning of the whole word</label><input id="wg" name="gloss" maxlength="120" value="' + esc(g.gloss || '') + '">' +
      '<label for="ww">Why?</label><input id="ww" name="why" maxlength="600" placeholder="What is wrong, and why. A reference helps.">' + ABOUT + ACTIONS + '</form>';
    const f = box.querySelector('form'), list = f.querySelector('.parts'), out = f.querySelector('.joincheck');
    const rows = () => [...list.querySelectorAll('.part')].map((r) => { const i = r.querySelectorAll('input'); return { text: i[0].value.trim(), lemma: i[1].value.trim(), gloss: i[2].value.trim() }; }).filter((x) => x.text);
    const check = () => {
      const ps = rows().map((x) => x.text);
      if (!ps.length || !window.ThJoin) { out.className = 'joincheck'; out.textContent = ''; return false; }
      const all = window.ThJoin.rejoin(ps.map((x) => x.normalize('NFC')));
      const ok = all.has(surface.normalize('NFC'));
      const shown = [...all].slice(0, 3).map(esc).join(', ');
      out.className = 'joincheck ' + (ok ? 'ok' : 'no');
      out.innerHTML = ok ? '<b>Joins back to <span lang="ta">' + esc(surface) + '</span>.</b>'
        : '<b>Doesn\'t join back.</b> <span lang="ta">' + ps.map(esc).join(' + ') + '</span> joins as <span lang="ta">' + shown + '</span>, not <span lang="ta">' + esc(surface) + '</span>.';
      return ok;
    };
    list.addEventListener('input', check);
    list.addEventListener('click', (e) => { if (e.target.closest('.x')) { e.target.closest('.part').remove(); check(); } });
    f.querySelector('[data-add]').onclick = () => { list.insertAdjacentHTML('beforeend', partRow({ text: '' })); list.lastElementChild.querySelector('input').focus(); };
    f.querySelector('[data-cancel]').onclick = () => { box.innerHTML = ''; };
    check();
    box.scrollIntoView({ block: 'nearest' });
    list.querySelector('input').focus();
    f.onsubmit = (e) => {
      e.preventDefault();
      const msg = f.querySelector('.msg'), ps = rows();
      if (!ps.length) { msg.className = 'msg err'; msg.textContent = 'Add at least one part.'; return; }
      if (f.why.value.trim().length < 10) { msg.className = 'msg err'; msg.textContent = 'Say briefly what is wrong.'; return; }
      send(f, { kind: 'word', wi: wkey(li, j), surface: surface, parts: ps, gloss: f.gloss.value, why: f.why.value, joins: check(),
        current: { parts: (w.parts || []), gloss: w.gloss || '' } });
    };
  }

  document.addEventListener('click', (e) => {
    if (!cur) return;
    const fix = e.target.closest('.word .fix');
    if (fix) wordForm(parseInt(fix.dataset.li, 10), parseInt(fix.dataset.j, 10));
    if (e.target.id === 'tbtn') translationForm();
  });

  // Where each meter is explained on the yāppu page.
  function yappuAnchor(m) {
    m = (m || '').toLowerCase();
    if (m.includes('veṇpā') || m.includes('veṇceṉtuṟai')) return 'venpa';
    if (m.includes('vañci')) return 'vancippa';
    if (m.includes('kali')) return 'kalippa';
    if (m.includes('āciriyappā')) return 'aciriyappa';
    return 'meters';
  }

  function meter(p) {
    const s = p.scan;
    return '<p style="font-size:18px;font-weight:700">' + esc(s.meter[0].toUpperCase() + s.meter.slice(1)) +
      ' <a class="small" style="font-weight:600" href="/yappu#' + yappuAnchor(s.meter) + '">How this meter works</a></p>' + meterCite(p) +
      '<ul class="checks">' + s.checks.map((c) => '<li><span aria-hidden="true">' + (c.ok ? '✓' : '·') + '</span> <b>' + esc(c.name) + ':</b> ' + esc(c.detail) + '</li>').join('') + '</ul>' +
      '<div style="display:flex;flex-direction:column;gap:8px;margin-top:10px">' + s.lines.map((ln, i) => '<div style="display:flex;flex-wrap:wrap;gap:8px;align-items:baseline"><span class="small muted" style="width:52px">Line ' + (i + (p.start || 1)) + '</span>' +
        ln.map((f) => '<span class="foot"><span lang="ta">' + esc(f.text) + '</span><a class="small muted" href="/yappu#feet">' + esc(f.foot) + '</a></span>').join('') + '</div>').join('') + '</div>' +
      (p.poem && p.text === 'pattuppattu' ? '<p class="small muted" style="margin-top:12px">The checks above are for the whole poem; the lines are this section\'s.</p>' : '') +
      (p.text !== 'kuruntokai' ? '<p class="small muted" style="margin-top:12px">This text is printed word by word, so the division into feet is the scanner\'s best fit.</p>' : '');
  }

  const modern = (p) => (p.ai && p.ai.modern ? '<p lang="ta" style="font-family:var(--ta-ui);font-size:19px;line-height:1.7">' + esc(p.ai.modern) + '</p><p class="small muted">AI rendering in today\'s Tamil</p>'
    : '<p class="pending">Being prepared.</p>') + (p.ai && p.ai.literal ? '<p class="small muted" style="font-weight:600;margin-top:16px">Word for word</p><p>' + esc(p.ai.literal) + '</p>' : '');
  const explain = (p) => (p.ai && p.ai.explanation ? '<p style="font-size:17px;line-height:1.7">' + esc(p.ai.explanation) + '</p><p class="small muted">AI explanation</p>' : '<p class="pending">Being prepared.</p>');

  function side(slug, T, p) {
    const c = p.colophon, t = tinai(c.tinai);
    if (T.epic) {
      const PART = { kātai: 'Kātai', patikam: 'Patikam', sarukkam: 'Sarukkam' }[T.part || 'kātai'];
      const r = [[PART, '<span lang="ta">' + esc(c.title_ta) + '</span><br><span class="small muted">' + esc(p.poem.title) + '</span>'],
        ['Poet', esc(c.poet_tr) + '<br><span lang="ta" class="small">' + esc(c.poet_ta) + '</span>']];
      if (c.note_ta) r.push(['Editor\'s note', (c.note_en ? esc(c.note_en) + '<br>' : '') + '<span lang="ta" class="small">' + esc(c.note_ta) + '</span>']);
      return '<section class="card tinai-card">' +
        (c.kantam ? '<p class="eyebrow">Book (kāṇṭam)</p><p lang="ta" style="font-size:28px;font-weight:700">' + esc(c.kantam_ta) + '</p>' + '<p class="muted">' + esc(c.kantam) + '</p>'
          : '<p class="eyebrow">' + esc(T.title) + '</p><p lang="ta" style="font-size:28px;font-weight:700">' + esc(T.ta) + '</p>') +
        '<dl class="facts">' + r.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
        credit(slug, p) + '<div style="margin-top:6px"><a href="/anthology?t=' + slug + '">All the ' + (T.part || 'kātai') + 's →</a></div></section>';
    }
    if (T.kind === 'songs') {
      const r = [['Song', '<span lang="ta">' + esc(c.title_ta || '') + '</span>'], ['Section', esc(c.section || '')]];
      if (c.notes && c.notes.length) r.push(['Notes', '<span lang="ta" class="small">' + c.notes.map(esc).join('<br>') + '</span>']);
      r.push(['Poet', 'Subramania Bharati<br><span lang="ta" class="small">சுப்பிரமணிய பாரதியார்</span>']);
      return '<section class="card tinai-card"><p class="eyebrow">Bhāratiyār</p><p lang="ta" style="font-size:24px;font-weight:700">' + esc(c.title_ta || '') + '</p>' +
        '<dl class="facts">' + r.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
        credit(slug, p) + '<div style="margin-top:6px"><a href="/anthology?t=' + slug + '">All the songs →</a></div></section>';
    }
    if (T.kk && !c.tinai) {
      const r = [];
      if (c.turai_ta) r.push(['Heading', '<span lang="ta">' + esc(c.turai_ta) + '</span>']);
      if (c.poet_ta) r.push(['Poet', esc(c.poet_tr) + '<br><span lang="ta" class="small">' + esc(c.poet_ta) + '</span>']);
      const ch = c.chapter && !/^\d/.test(c.chapter) ? c.chapter : '';
      return '<section class="card tinai-card">' +
        '<p class="eyebrow">' + (ch ? 'Chapter' : T.title) + '</p><p lang="ta" style="font-size:26px;font-weight:700">' + esc(ch || T.ta) + '</p>' +
        '<p class="muted">' + (T.group || 'Patiṉeṇkīḻkkaṇakku, the eighteen shorter works') + '</p>' +
        '<dl class="facts">' + r.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
        credit(slug, p) + '<div style="margin-top:6px"><a href="/anthology?t=' + slug + '">All of ' + esc(T.title) + ' →</a></div></section>';
    }
    const rows = [];
    if (c.speaker_ta) rows.push(['Who speaks', (c.speaker_en ? esc(c.speaker_en[0].toUpperCase() + c.speaker_en.slice(1)) + '<br>' : '') + '<span lang="ta" class="small">' + esc(c.speaker_ta) + '</span>']);
    if (c.section_ta) rows.push(['Section', '<span lang="ta">' + esc(c.section_ta) + '</span>' + (p.text === 'kalittokai' && c.poet_ta ? '<br><span class="small muted">Poet as tradition assigns the section</span>' : '')]);
    if (c.subject_ta) rows.push(['Sung to', '<span lang="ta">' + esc(c.subject_ta) + '</span>']);
    if (c.pan_ta) rows.push(['Paṇ (mode)', '<span lang="ta">' + esc(c.pan_ta) + '</span>']);
    if (c.music_ta) rows.push(['Music by', '<span lang="ta">' + esc(c.music_ta) + '</span>']);
    if (c.title_ta) rows.push([p.poem ? 'Poem' : 'Title (peyar)', '<span lang="ta">' + esc(c.title_ta) + '</span>']);
    if (c.turai_ta) rows.push(['Theme (tuṟai)', '<span lang="ta">' + esc(c.turai_ta) + '</span>']);
    if (c.tukku_ta) rows.push(['Meter (tūkku)', '<span lang="ta">' + esc(c.tukku_ta) + '</span>']);
    if (c.vannam_ta) rows.push(['Rhythm (vaṇṇam)', '<span lang="ta">' + esc(c.vannam_ta) + '</span>']);
    if (c.addressed_ta) rows.push(['Addressed to', '<span lang="ta">' + esc(c.addressed_ta) + '</span>']);
    if (c.decad) rows.push(typeof c.decad === 'number'
      ? ['Ten (pattu)', ['', '', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth', 'Seventh', 'Eighth', 'Ninth'][c.decad] + ' ten']
      : ['Group of ten', '<span lang="ta">' + esc(c.decad) + '</span>']);
    if (c.poet_ta) rows.push(['Poet', esc(c.poet_tr) + '<br><span lang="ta" class="small">' + esc(c.poet_ta) + '</span>']);
    return '<section class="card tinai-card"' + (t ? ' style="border-top:6px solid ' + t.color + '"' : '') + '>' +
      '<p class="eyebrow">Tiṇai</p><p lang="ta" style="font-size:28px;font-weight:700;' + (t ? 'color:' + t.color : '') + '">' + esc(c.tinai_ta || '—') + '</p>' +
      '<p class="muted">' + (t ? t.en + ' · ' + t.land.toLowerCase() + ' · ' + t.mood.toLowerCase() : esc(c.tinai ? c.tinai[0].toUpperCase() + c.tinai.slice(1) : 'Not given in the colophon')) + '</p>' +
      '<dl class="facts">' + rows.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
      '<p class="small muted">From the anthology\'s colophon.</p>' + credit(slug, p) +
      (t ? '<p style="margin:8px 0 2px">' + cite(19, 5, 11, 'the tiṇais, their lands and times') + '</p>' : '') +
      (c.tinai === 'pāṭāṇ' ? '<p style="margin:8px 0 2px">' + cite(20, 20, 0, 'pāṭāṇ, praise') + '</p>' : '') +
      '<div style="display:flex;flex-direction:column;gap:6px;margin-top:6px">' +
      (t ? '<a href="/tinai?t=' + encodeURIComponent(t.id) + '">About ' + t.en + ' →</a>' : '') +
      (c.tinai ? '<a href="/anthology?t=' + slug + '&tinai=' + encodeURIComponent(c.tinai) + '">More ' + (t ? t.en : esc(c.tinai[0].toUpperCase() + c.tinai.slice(1))) + ' poems in ' + T.title + ' →</a>' : '') +
      '</div></section>';
  }

  // ---- tiṇai explorer: /tinai
  async function explorer() {
    const q = new URLSearchParams(location.search);
    Th.crumbs('<a href="/library">Library</a> › <strong>Tiṇai</strong>');
    let cur = tinai(q.get('t')) ? q.get('t') : 'kuṟiñci';
    const idx = await Th.json('/data/kuruntokai/index.json');
    const pick = document.getElementById('pick'), panel = document.getElementById('panel');
    const draw = () => {
      pick.innerHTML = AKAM.map((t) => '<button type="button" class="land" data-id="' + t.id + '" aria-pressed="' + (t.id === cur) + '" style="--c:' + t.color + '">' +
        '<span lang="ta" style="font-size:22px;font-weight:700">' + t.ta + '</span><span style="font-weight:600">' + t.en + '</span><span class="small">' + t.land + '</span></button>').join('');
      const t = tinai(cur), ps = idx.poems.filter((p) => p.tinai === cur);
      const feat = ps.find((p) => p.ai) || ps[0];
      panel.style.borderTopColor = t.color;
      panel.innerHTML = '<div style="display:flex;gap:12px;align-items:baseline;flex-wrap:wrap"><h2 lang="ta" style="font-size:32px;color:' + t.color + '">' + t.ta + '</h2><span class="muted">' + t.en + ' · ' + t.land + '</span></div>' +
        '<dl class="facts">' + [['Mood (uripporuḷ)', t.mood + ' · <span lang="ta">' + t.moodTa + '</span>'], ['Time of day', t.time], ['Season', t.season], ['Deity', t.god], ['Flower or tree', t.flower],
          ['Poems set here', '<a href="/anthology?t=kuruntokai&tinai=' + encodeURIComponent(t.id) + '">' + ps.length + ' in Kuṟuntokai</a>']].map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('') + '</dl>' +
        (feat ? '<div style="border-top:1px solid var(--rule);padding-top:14px"><p class="eyebrow">A poem from here</p><p lang="ta" style="font-size:20px;line-height:1.6;margin-top:6px">' + esc(feat.first) + '…</p>' +
          '<a href="/poem?t=kuruntokai&n=' + feat.n + '">Kuṟuntokai ' + feat.n + ' · ' + esc(feat.poet) + ' →</a></div>' : '');
    };
    pick.addEventListener('click', (e) => { const b = e.target.closest('button[data-id]'); if (b) { cur = b.dataset.id; history.replaceState(null, '', '?t=' + encodeURIComponent(cur)); draw(); } });
    draw();
    quiz(idx);
  }

  // Test yourself: who is speaking? The answer key is the colophon.
  function quiz(idx) {
    const box = document.getElementById('quiz');
    const pool = idx.poems.filter((p) => /heroine|friend|hero \(|foster/.test(p.speaker));
    const opts = ['the heroine (talaivi)', 'her friend (tōḻi)', 'the hero (talaivaṉ)', 'the foster-mother (cevili)'];
    const ask = () => {
      const p = pool[Math.floor(Math.random() * pool.length)];
      box.innerHTML = '<p class="eyebrow">Test yourself</p><h2 style="font-size:22px">Kuṟuntokai ' + p.n + ': who is speaking?</h2>' +
        '<p lang="ta" style="font-size:19px;line-height:1.6">' + esc(p.first) + '…</p><a class="small" href="/poem?t=kuruntokai&n=' + p.n + '">Read the whole poem first</a>' +
        '<div class="opts" role="group" aria-label="Choose the speaker">' + opts.map((o) => '<button type="button" data-o="' + esc(o) + '">' + esc(o[0].toUpperCase() + o.slice(1)) + '</button>').join('') + '</div><p class="verdict" role="status"></p>';
      box.querySelector('.opts').onclick = (e) => {
        const b = e.target.closest('button[data-o]');
        if (!b) return;
        const right = b.dataset.o === p.speaker;
        box.querySelectorAll('.opts button').forEach((x) => { x.disabled = true; if (x.dataset.o === p.speaker) x.classList.add('right'); });
        if (!right) b.classList.add('wrong');
        box.querySelector('.verdict').innerHTML = (right ? '<b>Right.</b> ' : '<b>Not this time.</b> ') + 'The colophon says ' + esc(p.speaker) + ' is speaking. <button type="button" class="linkbtn" id="again">Try another poem</button>';
        box.querySelector('#again').onclick = ask;
      };
    };
    ask();
  }

  window.ThSangam = { list, poem, explorer, AKAM, TEXTS };
})();
