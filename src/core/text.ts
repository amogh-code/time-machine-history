// Splitting text into sentences and words. Shared by the builder, the page and the tests.

const ABBR = /(?:^|[\s(“"‘'—-])(?:Mr|Mrs|Ms|Dr|St|Sts|Messrs|Mme|Mdme|Mdlle|Madlle|Mdme|Prof|Gen|Col|Capt|Lieut|Lt|Maj|Sergt|Sgt|Gov|Sen|Rep|Hon|Rev|Esq|Jr|Sr|No|Nos|Vol|vol|pp?|ch|chap|cf|viz|etc|i\.e|e\.g|A\.M|P\.M|a\.m|p\.m|B\.C|A\.D|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|lat|long|lbs?|oz|ft|in|deg|Sl|Kh|Sh|Ld|Bp|Abp|Cos|Bart|Wm|Geo|Chas|Thos|Jas|Sam|Benj|vs|v|c|ca|[A-Z])\.$/;

export function sentences(p: string): string[] {
  const out: string[] = []; let start = 0;
  const re = /[.!?…]+["'”’)\]]*(?=\s+|$)/g; let m: RegExpExecArray | null;
  while ((m = re.exec(p))) {
    const end = m.index + m[0].length, head = p.slice(start, end), next = p.slice(end).trimStart();
    if (m[0][0] === '.' && m[0].length === 1 && ABBR.test(head)) { if (!(next === '')) continue; }
    if (next && /^[a-z,;:]/.test(next)) continue;                       // "What!" said he
    if (next && /^[—-]+\s?[a-z]/.test(next)) continue;
    out.push(head.trim()); start = end;
  }
  const rest = p.slice(start).trim(); if (rest) out.push(rest);
  return out;
}

export const words = (s: string) => s.trim() ? s.trim().split(/\s+/).length : 0;

const FOLD: Record<string, string> = { æ: 'ae', œ: 'oe', ß: 'ss', ø: 'o', ł: 'l', đ: 'd', ð: 'd', þ: 'th' };
export function fold(s: string): string {
  return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[æœßøłđðþ]/gi, c => FOLD[c.toLowerCase()] || c).replace(/[’‘ʼ]/g, "'");
}

const IRREG: Record<string, string> = {};
`was:be were:be been:be is:be are:be am:be being:be had:have has:have having:have did:do does:do done:do doing:do went:go gone:go goes:go going:go said:say says:say
thought:think thoughts:think wrote:write written:write writing:write men:man women:woman children:child died:die dead:die death:die deaths:die dying:die dies:die lives:life lived:live living:live
knew:know known:know saw:see seen:see made:make took:take taken:take gave:give given:give came:come felt:feel feeling:feel feelings:feel told:tell heard:hear left:leave lost:lose loss:lose losing:lose slept:sleep asleep:sleep
ate:eat eaten:eat drank:drink drunk:drink fought:fight fell:fall fallen:fall bought:buy brought:bring taught:teach caught:catch found:find held:hold kept:keep met:meet paid:pay read:read ran:run sold:sell sent:send
spoke:speak spoken:speak speech:speak stood:stand stole:steal stolen:steal swam:swim wept:weep won:win worn:wear wore:wear beaten:beat became:become began:begin begun:begin born:birth birthday:birth broke:break broken:break chosen:choose chose:choose
drew:draw drawn:draw drawing:draw flew:fly flown:fly flying:fly flight:fly forgot:forget forgotten:forget froze:freeze frozen:freeze grew:grow grown:grow hid:hide hidden:hide rode:ride ridden:ride rose:rise sang:sing sung:sing singing:sing song:sing songs:sing
slaves:slave slavery:slave enslaved:slave enslave:slave slaveholders:slave slaveholder:slave slaveholding:slave negroes:negro mice:mouse feet:foot teeth:tooth wives:wife lovers:love loved:love loving:love beloved:love loves:love lover:love
married:marry marriage:marry marrying:marry marries:marry wedding:marry wed:marry gods:god godly:god believed:believe belief:believe beliefs:believe believing:believe believes:believe religious:religion religions:religion
sick:ill sickness:ill illness:ill unwell:ill ills:ill friends:friend friendship:friend friendly:friend enemies:enemy countries:country burned:burn burnt:burn burning:burn fires:fire plays:play played:play playing:play
deaf:deaf deafness:deaf blind:blind blindness:blind hungry:hunger afraid:fear fears:fear feared:fear fearing:fear frightened:fear fright:fear better:good best:good happier:happy happiness:happy happily:happy sadness:sad angry:anger
educated:education educate:education taught:teach teaching:teach teachers:teach teacher:teach voices:voice wars:war armies:army battles:battle kings:king queens:queen poorest:poor poverty:poor richest:rich riches:rich wealth:rich wealthy:rich
free:free freedom:free freed:free liberty:free prisoners:prison prisoner:prison imprisoned:prison imprisonment:prison jail:prison gaol:prison killed:kill killing:kill evolution:evolve evolved:evolve species:species electricity:electric electrical:electric`
  .split(/\s+/).forEach(x => { const [a, b] = x.split(':'); if (a) IRREG[a] = b; });

export function stem(w: string): string {
  if (IRREG[w]) return IRREG[w];
  if (w.length < 4) return w;
  if (w.endsWith("'s")) w = w.slice(0, -2);
  if (IRREG[w]) return IRREG[w];
  if (w.endsWith('ies') && w.length > 4) w = w.slice(0, -3) + 'y';
  else if (/(ss|us|is)$/.test(w)) return w;
  else if (/(sses|shes|ches|xes|zes)$/.test(w)) w = w.slice(0, -2);
  else if (w.endsWith('s')) w = w.slice(0, -1);
  if (IRREG[w]) return IRREG[w];
  const dbl = (x: string) => /([bdfgmnprt])\1$/.test(x) ? x.slice(0, -1) : x;
  if (w.endsWith('ing') && w.length > 5 && /[aeiouy]/.test(w.slice(0, -3))) w = dbl(w.slice(0, -3));
  else if (w.endsWith('ied') && w.length > 4) w = w.slice(0, -3) + 'y';
  else if (w.endsWith('ed') && w.length > 4 && /[aeiouy]/.test(w.slice(0, -2))) w = dbl(w.slice(0, -2));
  else if (w.endsWith('ly') && w.length > 5) w = w.slice(0, -2);
  if (w.endsWith('e') && w.length > 4) w = w.slice(0, -1);
  return w;
}

export function tokens(s: string): string[] {
  const t = fold(s).toLowerCase().replace(/(\w)'d\b/g, '$1ed').replace(/n't\b/g, ' not').match(/[a-z]+(?:'s)?|\d+/g) || [];
  return t.map(stem);
}

export const STOP = new Set(`a an the and or but if of to in on at by for with from as is be have do i you he she it we they me him her us them my your his its our their this that these those there here what which who whom whose when where why how
not no so than then too very can could will would shall should may might must about into over under again more most some any all each every both few other such only own same just also ever never up down out off
tell say said think thought feel view opinion mean know like thing much many really get got go come make let please sir madam ye thee thou thy hast hath unto upon yet still one two`.split(/\s+/).map(stem).concat(['be', 'have', 'do', 'go', 'say', 'think', 'feel']));
