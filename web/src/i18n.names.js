// Fallback for proper names that have no dictionary line (buildings, streets, peaks from the data):
// generic words are translated, and in English the rest is transliterated.
const LAT={а:'a',б:'b',в:'v',г:'g',д:'d',е:'e',ё:'yo',ж:'zh',з:'z',и:'i',й:'y',к:'k',л:'l',м:'m',н:'n',о:'o',п:'p',р:'r',с:'s',т:'t',у:'u',ф:'f',х:'kh',ц:'ts',ч:'ch',ш:'sh',щ:'shch',ъ:'',ы:'y',ь:'',э:'e',ю:'yu',я:'ya',ә:'a',ғ:'g',қ:'q',ң:'ng',ө:'o',ұ:'u',ү:'u',һ:'h',і:'i'};
export const latin=s=>s.replace(/№\s*/g,'No. ').replace(/[а-яёәғқңөұүһіъь]/gi,c=>{const l=LAT[c.toLowerCase()]??c;return c===c.toLowerCase()?l:l.charAt(0).toUpperCase()+l.slice(1)}).replace(/[«»]/g,'"');

// word or phrase | English | Kazakh. Longer phrases first.
const TERMS=`
бизнес-центр|business centre|бизнес-орталық
торговый дом|department store|сауда үйі
торговый центр|shopping centre|сауда орталығы
жилой комплекс|residential complex|тұрғын үй кешені
жилой квартал|residential block|тұрғын квартал
жилой дом|apartment block|тұрғын үй
жилая башня|residential tower|тұрғын мұнара
спорткомплекс|sports complex|спорт кешені
гипермаркет|hypermarket|гипермаркет
гостиница|hotel|қонақүй
гостевой дом|guest house|қонақ үйі
ТРЦ|mall|СОС
ТРК|mall|СОК
ТЦ|shopping centre|СО
ТК|trade centre|СК
ТД|trade house|СҮ
ЖК|residential complex|ТК
БЦ|business centre|БО
улица|St|көшесі
проспект|Ave|даңғылы
переулок|Lane|тұйық көшесі
микрорайон|microdistrict|шағынаудан
имени|named after|атындағы
корпус|block|корпус
блок|block|блок
дом|house|үй
башня|tower|мұнара
павильон|pavilion|павильон
ресторан|restaurant|мейрамхана
отель|hotel|отель
мечеть|mosque|мешіт
собор|cathedral|собор
церковь|church|шіркеу
храм|church|ғибадатхана
памятник|monument to|ескерткіші
фонтан|fountain|субұрқақ
арка|arch|арка
парк|park|саябақ
площадь|square|алаң
вокзал|station|вокзал
терминал|terminal|терминал
стадион|stadium|стадион
гимназия|gymnasium|гимназия
школа|school|мектеп
университет|University|университет
театр|theatre|театр
музей|museum|музей
шале|chalet|шале
вход|entrance|кіреберіс
западный|west|батыс
восточный|east|шығыс
северный|north|солтүстік
южный|south|оңтүстік
западная|west|батыс
восточная|east|шығыс
верхняя станция|top station|жоғарғы станция
нижняя станция|bottom station|төменгі станция
второй корпус|second building|екінші корпус
`.trim().split('\n').map(l=>l.split('|'));
const RE=TERMS.map(([ru,en,kk])=>[new RegExp('(?<![а-яё])'+ru+'(?![а-яё])',ru===ru.toUpperCase()?'g':'gi'),en,kk]);
export const nameEn=s=>latin(RE.reduce((x,[re,en])=>x.replace(re,en),s));
export const nameKk=s=>RE.reduce((x,[re,,kk])=>x.replace(re,kk),s);
