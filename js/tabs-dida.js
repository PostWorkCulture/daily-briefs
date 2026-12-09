/* Profile-aware tab navigation + compact Dida view. Depends on js/app.js. */
(function(){
  const nav=document.getElementById('primaryNav');
  const profileSwitch=document.getElementById('profileSwitch');
  const params=new URLSearchParams(location.search);
  const locked=params.get('locked')==='1';
  document.body.classList.add(locked?'profile-locked':'profile-unlocked');
  if(locked&&profileSwitch)profileSwitch.hidden=true;

  const baseRender=render;
  // loadProfile renders the views itself straight after render(); skip them here then.
  render=function(data){baseRender(data);if(!state.viewsPending)renderProfileViews(data,state.profile)};

  function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
  function aiCompany(item={}){
    // Headline and publisher decide the logo; a Google News redirect URL must not imply Google.
    const text=`${item.title||''} ${item.summary||''} ${item.source||''}`;
    const url=String(item.url||'').replace(/^https?:\/\/news\.google\.com\S*/i,'');
    const companies=[
      {name:'Google Gemini',match:/\b(?:gemini|google deepmind|deepmind)\b/i,src:'assets/company-logos/google-gemini.svg'},
      {name:'Anthropic',match:/\b(?:anthropic|claude)\b/i,src:'assets/company-logos/anthropic.svg'},
      {name:'OpenAI',match:/\b(?:openai|chatgpt)\b/i,src:'assets/company-logos/openai.svg'},
      {name:'Google',match:/\bgoogle\b|(?:^|\.)google\.[a-z.]+/i,src:'assets/company-logos/google.svg'},
      {name:'DeepSeek',match:/\bdeepseek\b/i,src:'assets/company-logos/deepseek.svg'},
      {name:'Qwen',match:/\b(?:qwen|alibaba)\b/i,src:'assets/company-logos/qwen.svg'},
      {name:'Moonshot',match:/\b(?:moonshot|kimi)\b/i,src:'assets/company-logos/moonshot.svg'}
    ];
    return companies.find(company=>company.match.test(text))||companies.find(company=>company.match.test(url))||null;
  }
  function sectionIcon(section,index=0,company=null){
    if(section==='ai'&&company){
      return `<img class="section-company-logo" src="${company.src}" alt="" aria-hidden="true">`;
    }
    const icons={
      ai:[
        '<rect x="5" y="5" width="14" height="14" rx="4"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M19 9h3M2 15h3M19 15h3"/><circle cx="12" cy="12" r="3"/>',
        '<path d="M12 3c.8 4.8 3.2 7.2 7.5 7.5-4.3.3-6.7 2.7-7.5 7.5-.8-4.8-3.2-7.2-7.5-7.5C8.8 10.2 11.2 7.8 12 3Z"/><path d="M19 16v5M16.5 18.5h5"/>',
        '<circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="7" r="2.5"/><circle cx="18" cy="17" r="2.5"/><path d="m8.4 10.9 7.2-3M8.4 13.1l7.2 3"/>'
      ],
      fun:[
        '<path d="M12 3 4 9v11h16V9Z"/><path d="M9 20v-7h6v7"/>',
        '<path d="M5 19 19 5M11 5h8v8"/><path d="M5 6v13h13"/>',
        '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2.2 4.8-4.8 2.2 2.2-4.8 4.8-2.2Z"/>'
      ]
    };
    const set=icons[section]||icons.ai;
    return `<svg viewBox="0 0 24 24" aria-hidden="true">${set[index%set.length]}</svg>`;
  }
  function deduplicateNews(items){
    const stopWords = new Set(['the','a','an','and','or','in','on','at','to','for','of','with','by','from','as','is','was','are','were','be','been','being','have','has','had','do','does','did','but','if','then','so','no','not','all','any','every','this','that','these','those','what','which','who','whom','whose','when','where','why','how','about','into','through','after','before','over','under','above','below','up','down','out','off','again','further','once','here','there','both','each','few','more','most','other','some','such','nor','only','own','same','than','too','very','can','will','just','should','now','reveals','reveal','everything','know','latest','remains','kingston','richmond','surrey','teddington','surbiton','elmbridge','london','borough','council']);
    const tokens = item => {
      const text = `${item?.title||''} ${item?.summary||''}`.toLowerCase().replace(/\bblaze\b/g, 'fire');
      return new Set((text.match(/[a-z0-9]+/g) || []).filter(w => !stopWords.has(w)));
    };
    const selected = [];
    for(const item of items||[]){
      const sig = tokens(item);
      let dup = false;
      for(const prev of selected){
        const prevSig = tokens(prev);
        let sharedCount = 0;
        let hasMarketFire = false;
        let hasPubOutdoor = false;
        for(const word of sig){
          if(prevSig.has(word)){
            sharedCount++;
            // Only a second story about the same market fire is a repeat; other fires are separate incidents.
            if((word === 'fire' || word === 'market') && sig.has('market') && sig.has('fire') && prevSig.has('market') && prevSig.has('fire')) hasMarketFire = true;
            if(word === 'pub' && (prevSig.has('outdoor') || prevSig.has('objections'))) hasPubOutdoor = true;
          }
        }
        if(hasMarketFire || hasPubOutdoor || sharedCount >= 3){
          dup = true;
          break;
        }
      }
      if(!dup) selected.push(item);
    }
    return selected;
  }
  const stripEmojis=str=>typeof window.stripEmojis==='function'?window.stripEmojis(str):String(str||'').replace(/\p{Extended_Pictographic}/gu,'').replace(/[\u{1F300}-\u{1F9FF}\u{2600}-\u{26FF}\u{2700}-\u{27BF}\u{2300}-\u{23FF}\u{2B50}\u{2B55}\u{FE0F}\u{200D}]/gu,'').replace(/\s{2,}/g,' ').trim();
  function story(item,section='',index=0){
    const tag=item?.url?'a':'article';
    const attrs=item?.url?` href="${esc(item.url)}" target="_blank" rel="noopener noreferrer"`:'';
    const metaText=esc(item?.source||item?.meta||'');
    const titleText=esc(stripEmojis(item?.title||'Untitled'));
    if(section==='ai'){
      const company=aiCompany(item);
      const companyAttrs=company?` section-story-icon-company" data-company="${esc(company.name)}`:'';
      const icon=`<span class="section-story-icon section-story-icon-ai${companyAttrs}">${sectionIcon('ai',index,company)}</span>`;
      return `<${tag} class="tab-story story-row section-story section-story-ai"${attrs}>${icon}<div class="story-copy"><h4 class="story-title">${titleText}</h4><span class="meta story-meta">${metaText}</span></div><span class="story-arrow" aria-hidden="true">↗</span></${tag}>`;
    }
    return `<${tag} class="tab-story news-card section-story section-story-news"${attrs}><div class="section-story-copy"><h4 class="story-title">${titleText}</h4><span class="meta story-meta">${metaText}</span></div></${tag}>`;
  }
  function cleanMojibake(str){
    if(!str)return '';
    return String(str)
      .replace(/Ã¢â‚¬â€œ|â€“/g,'–')
      .replace(/Ã‚Â·|Â·/g,'·')
      .replace(/Ã‚Â£|Â£/g,'£')
      .replace(/Ã¢â‚¬â„¢|â€™/g,"'")
      .replace(/Ã¢â‚¬Å“|Ã¢â‚¬Â|â€œ|â€/g,'"')
      .replace(/ÃƒÂ©|Ã©/g,'é')
      .replace(/\uFFFD/g,'-');
  }
  function funSaleCard(item){
    const headline=cleanMojibake(item.saleHeadline||(item.title?`${item.title.replace(/ Event| Shopping.*$/i,'')} Now On`:'Sale Now On'));
    const dates=cleanMojibake(item.saleDate||item.when||'');
    const discount=cleanMojibake(item.discount||item.cost||'');
    return `<a class="tab-story fun-sale-card" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer"><div class="fun-sale-copy"><h4 class="fun-sale-title">${esc(headline)}</h4><div class="fun-sale-meta"><span class="fun-sale-date">${esc(dates)}</span><span class="fun-sale-sep" aria-hidden="true">·</span><span class="fun-sale-discount">${esc(discount)}</span></div></div><span class="fun-sale-cta" aria-hidden="true">Shop ↗</span></a>`;
  }
  function detectFunTheme(item){
    const text=`${item.title||''} ${(item.tags||[]).join(' ')} ${item.summary||''}`.toLowerCase();
    if(/halloween|howl'?o'?ween|spook|trick-or-treat|pumpkin|ghost/i.test(text))return 'halloween';
    if(/christmas|xmas|festive|santa|carols?|ice[- ]rink/i.test(text))return 'christmas';
    if(/beer|cider|brew|wine|tasting/i.test(text))return 'festival';
    if(/autumn|art fair|craft fair|harvest/i.test(text))return 'autumn';
    if(/steam|bus museum|transport|railway|historic|engine/i.test(text))return 'heritage';
    if(/garden|kew|park|nature|wildlife|botanic/i.test(text))return 'nature';
    return 'default';
  }
  function splitFunTitle(title){
    const clean=String(title||'').trim();
    const suffixRegex=/\s+(Spooktacular|After-Dark Trail|Trick-or-Treat Trail|Light & Lantern Trail|Festive Ice Rink|Ice Rink|TransportFest|Beer Festival|steaming weekend|Steaming Weekend|Art Fair \d+|Art Fair|Christmas Market|European Christmas Market|Festival|Fair|Trail|Market|Weekend|Exhibition|Experience)$/i;
    const m=clean.match(suffixRegex);
    if(m){
      let main=clean.slice(0,m.index).trim();
      let sub=m[1].trim();
      if(sub.toLowerCase()==='steaming weekend')sub='Steaming Weekend';
      return {main,sub};
    }
    if(/^Halloween at\s+/i.test(clean)){
      return {main:'HALLOWEEN',sub:clean.replace(/^Halloween\s+/i,'')};
    }
    if(/^Christmas at\s+/i.test(clean)){
      return {main:'CHRISTMAS',sub:clean.replace(/^Christmas\s+/i,'')};
    }
    const parts=clean.split(/\s*[:–—·]\s*/);
    if(parts.length>1){
      return {main:parts[0].trim(),sub:parts.slice(1).join(' ').trim()};
    }
    const words=clean.split(' ');
    if(words.length>3){
      return {main:words.slice(0,-2).join(' '),sub:words.slice(-2).join(' ')};
    }
    return {main:clean,sub:'Experience'};
  }
  function funKicker(theme){
    switch(theme){
      case 'halloween':return 'Join us for a spooky family celebration and adventure!';
      case 'christmas':return 'Join us for a magical festive holiday celebration!';
      case 'autumn':return 'Join us for an inspiring celebration of art and craft!';
      case 'heritage':return 'Join us for a historic transport and steam celebration!';
      case 'festival':return 'Join us for a lively celebration of local food, drink and music!';
      case 'nature':return 'Join us for an inspiring outdoor botanical adventure!';
      default:return 'Join us for an unforgettable family celebration and adventure!';
    }
  }
  function funStory(item,index=0){
    const theme=detectFunTheme(item);
    const {main,sub}=splitFunTitle(cleanMojibake(item.title));
    const kicker=funKicker(theme);
    const cleanWhen=cleanMojibake(item.when||'');
    const dateText=esc(cleanWhen.replace(/\s*·\s*/g,' | '));
    const location=cleanMojibake(item.location||'');
    const summary=cleanMojibake(item.summary||'');
    const ages=cleanMojibake(item.ages||'');
    const cost=cleanMojibake(item.cost||'');
    return `<article class="tab-story fun-story fun-poster fun-theme-${theme}" data-fun-tags="${esc((item.tags||[]).join(' '))}"><div class="fun-story-copy fun-poster-frame"><div class="fun-poster-header"><div class="fun-poster-intro">${esc(kicker)}</div><h4 class="fun-poster-title">${esc(main)}</h4><div class="fun-poster-sub">${esc(sub)}</div><p class="fun-location">${esc(location)}</p><div class="fun-date-pill">${dateText}</div></div><p class="fun-poster-summary">${esc(summary)}</p><dl class="fun-details">${[['Type',item.kind==='event'?'Dated event':'Regular place to visit'],['When',cleanWhen],['Ages',ages],['Cost',cost]].map(([label,value])=>`<div class="fun-field"><dt>${label}</dt><dd>${esc(value)}</dd></div>`).join('')}</dl><div class="fun-poster-actions"><a class="fun-link" href="${esc(item.url)}" target="_blank" rel="noopener noreferrer">Details &amp; booking ↗</a><a class="fun-route" href="https://www.google.com/maps/dir/?api=1&amp;origin=KT8+2LE&amp;destination=${encodeURIComponent(location)}&amp;travelmode=driving" target="_blank" rel="noopener noreferrer">Check drive ↗</a></div><small class="fun-source">${esc(item.source)}</small></div></article>`;
  }
  function group(title,items,section=''){
    const key=String(title||section||'items').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
    const heading=title?`<h3>${esc(title)}</h3>`:'';
    if(section==='fun'){
      const isSale=item=>Boolean(item.isSale||(item.tags||[]).some(t=>/^sales?$/i.test(t)));
      const sales=items.filter(isSale);
      const activities=items.filter(item=>!isSale(item));
      const salesStrip=sales.length?`<div class="fun-sales-grid">${sales.map(funSaleCard).join('')}</div>`:'';
      const activityCards=activities.map((item,index)=>funStory(item,index)).join('');
      const content=items.length?`${salesStrip}<div class="tab-list">${activityCards}</div>`:'<div class="empty">Nothing listed today.</div>';
      return `<section class="tab-group tab-group-fun" data-section-key="${esc(key)}">${heading}${content}</section>`;
    }
    const list=(items||[]).slice(0,12);
    const stories=list.map((item,index)=>story(item,section,index));
    const isAi=section==='ai';
    const listClass=isAi?'tab-list single-line-list':'tab-list news-grid';
    const content=stories.length?stories.join(''):'<div class="empty">Nothing listed today.</div>';
    return `<section class="tab-group${section?` tab-group-${section}`:''}" data-section-key="${esc(key)}">${heading}<div class="${listClass}">${content}</div></section>`;
  }
  function aiOrder(items){
    const text=x=>`${x.title||''} ${x.source||''} ${x.summary||''} ${String(x.url||'').replace(/^https?:\/\/news\.google\.com\S*/i,'')}`;
    const isAnthropic=x=>/\b(?:anthropic|claude)\b|(?:^|[/.])anthropic\.com/i.test(text(x));
    const isGoogle=x=>!isAnthropic(x)&&/\b(?:google|deepmind|gemini|gemma)\b|(?:^|[/.])(?:google|deepmind)\.[a-z.]+/i.test(text(x));
    const isChinese=x=>/\b(?:deepseek|qwen|alibaba|moonshot|kimi|baidu|ernie|zhipu|minimax|01\.ai)\b/i.test(text(x));
    // 9 Dec 2026: same rules as the Home AI tile (v7.3/v7.8): non-article pages hidden,
    // stock-market items last within the Claude group, then one copy of each story.
    const finance=x=>/\bstocks?\b|\bshares?\b|\bIPO\b|\brall(y|ied|ies)\b|\$\d|\bvaluation\b/i.test(x.title||'');
    const article=x=>(String(x?.title||'').match(/[A-Za-z0-9’']+/g)||[]).length>=3&&!(/^https?:\/\/(www\.)?anthropic\.com\//i.test(x.url||'')&&!/anthropic\.com\/(news|research|engineering)\//i.test(x.url||''))
      &&!/stock price,? news,? (&|and )?quote|\(\d{3,5}\.(HK|SS|SZ|T|KS)\)|co-?founders? (&|and) executives/i.test(`${x.title} ${x.source||''}`);
    const tier=x=>isAnthropic(x)?(finance(x)?0.5:0):(isGoogle(x)?1:(isChinese(x)?3:2));
    const sorted=[...(items||[])].filter(article).sort((a,b)=>{
      const diff=tier(a)-tier(b);
      if(diff!==0)return diff;
      return (Date.parse(b.publishedAt||'')||0)-(Date.parse(a.publishedAt||'')||0);
    });
    return dedupeAiStories(sorted);
  }
  const AI_STOP=new Set(`a an the and or but of in on at to for with by from as into over under about after before amid via vs is are was were be been being has have had do does did will would could should may might can its it this that these those new says said report reports reported according source sources exclusive live update first more most than just now how why what who when where which here there not no up down out off anthropic anthropics claude openai openais chatgpt google googles deepmind gemini meta microsoft nvidia apple amazon deepseek qwen alibaba moonshot kimi baidu ernie zhipu minimax xai grok mistral ai artificial intelligence model models company companies firm startup lab labs tech technology`.split(' '));
  const AI_SYN={subpoenaed:'subpoena',subpoenas:'subpoena',valuation:'value',valued:'value',valuations:'value',lawsuit:'sue',sues:'sue',sued:'sue',launches:'launch',launched:'launch',releases:'release',released:'release'};
  // 9 Dec 2026: mirror of AI_STORY_SYNONYMS in scripts/refresh.py ("bans/blocks/bars ... break/crack encryption").
  ['bans','banned','banning','block','blocks','blocked','blocking','bar','bars','barred','barring','locks'].forEach(w=>{AI_SYN[w]='ban'});
  ['breaks','breaking','crack','cracks','cracked','cracking','codebreaking','codebreaker','codebreakers'].forEach(w=>{AI_SYN[w]='break'});
  ['encryption','encrypted','cryptography','cryptographic'].forEach(w=>{AI_SYN[w]='encrypt'});
  function aiStoryTokens(item){
    const words=String(item?.title||'').toLowerCase().replace(/\u2019/g,"'").match(/[a-z0-9$][a-z0-9.$]*/g)||[];
    const out=new Set();
    for(let w of words){w=w.replace(/^\.+|\.+$/g,'').replace(/'s$/,'');w=AI_SYN[w]||w;if(w.length>=2&&!AI_STOP.has(w))out.add(w)}
    return out;
  }
  const AI_CO=/\b(anthropic|claude|openai|chatgpt|google|deepmind|gemini|meta|microsoft|nvidia|apple|amazon|deepseek|qwen|alibaba|moonshot|kimi|baidu|ernie|zhipu|z\.ai|glm|minimax|bytedance|doubao|tencent|hunyuan|xai|mistral)\b/i;
  const AI_CO_ALIAS={claude:'anthropic',chatgpt:'openai',deepmind:'google',gemini:'google',qwen:'alibaba',kimi:'moonshot',ernie:'baidu','z.ai':'zhipu',glm:'zhipu',doubao:'bytedance',hunyuan:'tencent'};
  const AI_TOPICS={value:['value','ipo','valuation','valued','valuations'],funding:['funding','raise','raises','raised','round'],legal:['sue','sues','sued','lawsuit','court','judge','settle','settlement','dispute','subpoena','subpoenas','subpoenaed','probe','investigation'],outage:['outage','down','disruption'],layoffs:['layoffs','layoff','cuts','jobs'],deal:['acquire','acquires','acquisition','buy','buys','merger']};
  function aiStoryCompany(item){const m=String(item?.title||'').match(AI_CO);if(!m)return '';const n=m[1].toLowerCase();return AI_CO_ALIAS[n]||n}
  function aiTopics(item){const w=new Set(String(item?.title||'').toLowerCase().match(/[a-z]+/g)||[]);return Object.keys(AI_TOPICS).filter(k=>AI_TOPICS[k].some(v=>w.has(v)))}
  const AI_MODEL=/\b(gemini|gemma|claude(?: opus| sonnet| haiku| fable)?|gpt|o\d|llama|grok|mistral|deepseek(?:-v)?|qwen|kimi(?: k)?|glm|ernie|muse spark)[\s-]?(\d+(?:\.\d+)?)\b/gi;
  function aiModelNames(item){const t=String(item?.title||'').toLowerCase();return new Set([...t.matchAll(AI_MODEL)].map(m=>`${m[1].replace('-v','').trim()} ${m[2]}`))}
  function sameAiStory(a,b){
    if(a?.url&&a.url===b?.url)return true;
    const ma=aiModelNames(a),mb=aiModelNames(b);
    if([...ma].some(n=>mb.has(n)))return true;
    const co=aiStoryCompany(a);
    if(co&&co===aiStoryCompany(b)){
      const ta=Date.parse(a?.publishedAt||''),tb=Date.parse(b?.publishedAt||'');
      const near=!ta||!tb||Math.abs(ta-tb)<=2*86400000;
      const tb2=aiTopics(b);
      if(near&&aiTopics(a).some(t=>tb2.includes(t)))return true;
    }
    const x=aiStoryTokens(a),y=aiStoryTokens(b);
    if(!x.size||!y.size)return false;
    let shared=0;x.forEach(w=>{if(y.has(w))shared++});
    const union=new Set([...x,...y]).size;
    return shared>=2||shared/union>=0.5;
  }
  function dedupeAiStories(items){
    const kept=[];
    for(const item of items||[]){if(!kept.some(prev=>sameAiStory(item,prev)))kept.push(item)}
    return kept;
  }
  // v7: Local, AI and Sweden show only stories from the last seven days.
  function withinWeek(items){const cutoff=Date.now()-7*86400000;return (items||[]).filter(item=>{const t=Date.parse(item?.publishedAt||'');return Number.isFinite(t)&&t>=cutoff&&t<=Date.now()+6*3600000})}
  window.briefWithinWeek=withinWeek;
  // 28 Nov 2026 (Pete): West/East Molesey and Hampton Court lead Local News; each group newest first.
  const HOME_AREA=/\b(?:west\s+molesey|east\s+molesey|molesey|hurst\s+(?:park|pool)|molesey\s+(?:heath|lock|boat\s+club)|apps\s+court\s+farm|imber\s+court|hampton\s+court)\b/i;
  function homeAreaFirst(items){const home=x=>HOME_AREA.test(`${x.title||''} ${x.summary||''}`)?0:1;return [...(items||[])].sort((a,b)=>home(a)-home(b)||(Date.parse(b.publishedAt||'')||0)-(Date.parse(a.publishedAt||'')||0))}
  window.briefHomeAreaFirst=homeAreaFirst;
  // 1 Dec 2026 (Pete): Molesey/Hampton Court stories win a place, but Local news is shown newest first.
  function localOrder(items,limit){return newestFirst(homeAreaFirst(items).slice(0,limit))}
  window.briefLocalOrder=localOrder;
  function newestFirst(items){return [...(items||[])].sort((a,b)=>(Date.parse(b.publishedAt||'')||0)-(Date.parse(a.publishedAt||'')||0))}

  function didaIcon(name){
    const paths={
      star:'<path d="m12 2.8 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9Z"/>',
      puzzle:'<path d="M8 3h4v3.1a2.2 2.2 0 1 0 4 0V3h5v6h-3.1a2.2 2.2 0 1 0 0 4H21v8h-7v-3.1a2.2 2.2 0 1 0-4 0V21H3v-7h3.1a2.2 2.2 0 1 0 0-4H3V3h5Z"/>',
      pencil:'<path d="m4 17.5-.8 3.3 3.3-.8L18.8 7.7l-2.5-2.5L4 17.5Z"/><path d="m14.8 6.7 2.5 2.5M15.8 5.7l1.5-1.5a1.4 1.4 0 0 1 2 0l.5.5a1.4 1.4 0 0 1 0 2l-1.5 1.5"/>',
      book:'<path d="M4 5.5c3.3-.8 5.9-.2 8 1.8v12c-2.1-2-4.7-2.6-8-1.8v-12Zm16 0c-3.3-.8-5.9-.2-8 1.8v12c2.1-2 4.7-2.6 8-1.8v-12Z"/>',
      play:'<path d="M4 8h16v10H4z"/><circle cx="8" cy="13" r="1"/><path d="M16 11v4M14 13h4"/>',
      leaf:'<path d="M20 4C11 4 5 8.5 5 15c0 3 2 5 5 5 6.5 0 10-7 10-16Z"/><path d="M4 21c3-5 7-8 12-11"/>',
      sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1"/>',
      search:'<circle cx="10.5" cy="10.5" r="5.5"/><path d="m15 15 5 5"/>',
      sprout:'<path d="M12 21v-9M12 15c-5 0-7-3-7-7 5 0 7 3 7 7Zm0-3c0-5 3-7 7-7 0 5-3 7-7 7Z"/>',
      move:'<path d="M4 16c3-6 6-9 10-9h4"/><path d="m15 4 3 3-3 3M5 16l3 1-1 3"/>',
      sparkle:'<path d="M12 2c.7 5.3 3.4 8 8 8-4.6 0-7.3 2.7-8 8-.7-5.3-3.4-8-8-8 4.6 0 7.3-2.7 8-8Z"/><path d="M19 16v6M16 19h6"/>',
      letters:'<path d="m4 19 4.5-14L13 19M5.5 14h6"/><path d="M15 10h3.5a2.5 2.5 0 0 1 0 5H15m0-5v9h4a2.5 2.5 0 0 0 0-5"/>',
      dice:'<rect x="4" y="4" width="16" height="16" rx="3"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="8" cy="16" r="1"/><circle cx="16" cy="16" r="1"/>',
      bolt:'<path d="m13 2-7 11h6l-1 9 7-12h-6l1-8Z"/>'
    };
    return `<svg class="dida-icon" viewBox="0 0 24 24" aria-hidden="true">${paths[name]||paths.sparkle}</svg>`;
  }

  const milestones=[
    ['Social & emotional',['Builds stronger friendships and practises fairness in games','Shows growing independence while still looking for reassurance','Talks about experiences, thoughts and feelings in more detail']],
    ['Language & communication',['Retells a story with a beginning, middle and end','Follows instructions with two or three steps','Uses a wider vocabulary and asks more detailed questions','Reads and writes some familiar words']],
    ['Thinking & learning',['Counts beyond 20 and starts counting backwards from 10','Recognises written numbers and connects them to quantities','Uses objects or drawings for simple adding and taking away','Understands days, routines and before or after','Stays with a chosen activity for longer stretches','Plans, tests and changes an idea when solving a problem']],
    ['Movement & independence',['Skips, hops and balances with more control','Throws and catches a ball more consistently','Uses pencils and scissors with growing control','Manages dressing, shoes, her school bag and simple home jobs with reminders']]
  ];
  const teach=[
    ['Reading power','Read a short page together, then spot one new word on signs, packets or books.'],
    ['Sound detective','Choose one sound or letter blend and hunt for words that use it.'],
    ['Number sense','Count real things beyond 20, compare groups, then add or take away one or two.'],
    ['Story thinking','After a story ask for the beginning, middle, ending and one different ending.'],
    ['Time and plans','Use a simple calendar to talk about yesterday, today, tomorrow and the week ahead.'],
    ['Independence','Let her choose clothes, clear her plate, pair socks and help pack her school bag.']
  ];
  const games=[
    ['Story Builder','Take turns adding a sentence to a ridiculous story. Add a colour, animal or place each turn.'],
    ['Rhyming Hunt','Pick a word and race to invent three rhymes, including silly ones.'],
    ['Number Treasure Hunt','Hide number cards 1–20, find them, order them and make simple pairs that total 10.'],
    ['Hopscotch Missions','Hop to a number, balance on one foot, then solve a tiny adding or taking-away challenge.'],
    ['Mini Shop','Price toys with pretend 1p, 2p, 5p and 10p coins and take turns as shopkeeper and customer.'],
    ['Sock Match Sprint','Match clean socks and sort them by person, colour or size.']
  ];
  const powers=[['Kindness','Notice when someone needs help and think of one thing she can do.'],['Confidence','Order food, ask a shop assistant a question or introduce herself.'],['Problem solving','Before stepping in, ask “What could we try first?”'],['Body confidence','Run, climb, balance, dance, throw, catch and get muddy.'],['Creativity','Keep drawing, building, pretending and making up absurd stories.'],['Family memory','Take one photo or tiny recording each month of a new obsession.']];
  const seasons={
    winter:['Winter missions','Cosy projects + outdoor mini-adventures',['Torch-light treasure hunt','Paper snowflakes and count the points','Build the tallest blanket den','Puddle or frost photo hunt','Make a warm-drink café and practise taking orders']],
    spring:['Spring missions','Growing, noticing and getting outside',['Plant something fast-growing','Six-colour spring scavenger hunt','Build a bug hotel','Draw a map to a playground','Make leaf or flower patterns']],
    summer:['Late-summer missions','Make the most of long, light days',['Garden mini-Olympics: hop, throw, balance, sprint','Picnic alphabet hunt','Trace shadows with chalk and revisit them later','Freeze tiny toys in ice and plan a rescue','Make a six-stop nature treasure map']],
    autumn:['Autumn missions','Leaves, darker evenings and making weather',['Leaf colour hunt','Conker or acorn counting challenge','Torch-lit indoor obstacle course','Design a Halloween creature and invent its story','Bake something simple and count the ingredients']],
    birthday:['Birthday runway · late November','Make the next birthday feel like an adventure',['Create a birthday adventure wish list','Let Dida design one part of her birthday','Make a handprint now and another on her birthday','Record a two-minute favourite-things interview','Build a birthday treasure hunt with a few playful clues']],
    christmas:['Christmas missions','Tiny traditions worth repeating',['Paper-chain countdown in number order','North Pole toy-delivery obstacle course','Invent a silly Christmas story','Do one kindness mission','Wrap an empty box together for folding and tape practice']]
  };
  function currentSeason(){const m=new Date().getMonth()+1;if(m===12||m<=2)return seasons.winter;if(m<=5)return seasons.spring;if(m<=8)return seasons.summer;return seasons.autumn}
  function fold(n,icon,title,strap,body){return `<details class="dida-fold"><summary><span class="dida-fold-icon">${didaIcon(icon)}</span><div><h4>${esc(title)}</h4><p>${esc(strap)}</p></div><span class="dida-num">${n}</span><b class="dida-plus" aria-hidden="true">+</b></summary><div class="dida-fold-body">${body}</div></details>`}
  function didaReferenceParts(){
    const day=Math.floor(Date.now()/86400000),learn=teach[day%teach.length],play=games[(day+2)%games.length],season=currentSeason(),quick=[['book','LEARN',learn[0],learn[1]],['play','PLAY',play[0],play[1]],['leaf','OUTSIDE / MAKE',season[0],season[2][day%season[2].length]]];
    const seasonal=Object.values(seasons).map(s=>`<section class="dida-season"><div class="dida-season-title"><span>${didaIcon('sun')}</span><div><h4>${esc(s[0])}</h4><p>${esc(s[1])}</p></div></div><div class="dida-season-list">${s[2].map((x,i)=>`<div class="dida-season-item"><span>${didaIcon(['pencil','search','sprout','move','sparkle'][i%5])}</span>${esc(x)}</div>`).join('')}</div></section>`).join('');
    const milestoneBody=`<div class="dida-reference">${milestones.map(m=>`<article class="dida-ref-card"><h5>${esc(m[0])}</h5><ul>${m[1].map(x=>`<li>${esc(x)}</li>`).join('')}</ul></article>`).join('')}</div>`;
    const teachBody=`<div class="dida-reference">${teach.map(x=>`<article class="dida-ref-card"><h5>${esc(x[0])}</h5><p>${esc(x[1])}</p></article>`).join('')}</div>`;
    const gamesBody=`<div class="dida-reference">${games.map(x=>`<article class="dida-ref-card"><h5>${esc(x[0])}</h5><p>${esc(x[1])}</p></article>`).join('')}</div>`;
    const powersBody=`<div class="dida-reference">${powers.map(x=>`<article class="dida-ref-card"><h5>${esc(x[0])}</h5><p>${esc(x[1])}</p></article>`).join('')}</div>`;
    const quickCards=quick.map(x=>`<article class="dida-quick"><span class="dida-quick-icon">${didaIcon(x[0])}</span><div><small>${esc(x[1])}</small><h4>${esc(x[2])}</h4><p>${esc(x[3])}</p></div></article>`).join('');
    const library=[fold('01','star','Age-six development','Grouped development markers for quick scanning.',milestoneBody),fold('02','letters','What to teach her now','Short real-life practice, not formal lessons.',teachBody),fold('03','dice','Games worth playing','Quick games that quietly practise useful skills.',gamesBody),fold('04','bolt','Little superpowers','Useful things to build across the year.',powersBody)].join('');
    return {seasonal, reference:`<div class="dida-library">${library}</div><p class="dida-source"><a href="https://stacks.cdc.gov/view/cdc/155268" target="_blank" rel="noopener">CDC ages 6–8 guide</a></p>`};
  }

  // 9 Dec 2026: one definition of each list, used by both the Home tiles
  // (js/living-sky.js) and the News/AI pages, so they can no longer disagree.
  const whatsOnRegex=/\b(?:what['’]?s\s+(?:going\s+)?on|what\s+is\s+(?:going\s+)?on|things\s+to\s+do)\b/i;
  const briefLists={
    local:data=>newestFirst(deduplicateNews(homeAreaFirst(withinWeek(data?.sections?.['Local news']).filter(item=>!whatsOnRegex.test(`${item.title||''} ${item.summary||''}`)))).slice(0,12)),
    sweden:data=>deduplicateNews(newestFirst(withinWeek(data?.sections?.Sweden))).slice(0,10),
    ai:data=>aiOrder(withinWeek(data?.sections?.AI)).slice(0,10)
  };
  window.briefLists=briefLists;
  function renderProfileViews(data,profile){
    if(nav)nav.dataset.profile=profile;
    window.syncBriefInbox(profile);
    const news=[];
    if(profile==='sofia'&&data.sections?.Sweden?.length)news.push(['Sweden',briefLists.sweden(data)]);
    news.push(['Local News',briefLists.local(data)]);
    document.getElementById('newsTabGroups').innerHTML=news.map(x=>group(x[0],x[1])).join('');
    document.getElementById('aiTabGroups').innerHTML=group('',briefLists.ai(data),'ai');
    const funItems=(data.sections?.Fun||[]).filter(item=>funEventInWindow(item));
    document.getElementById('funTabGroups').innerHTML=group('',funItems,'fun');
    document.getElementById('funCount').textContent=`${funItems.length} ${funItems.length===1?'event':'events'}`;
    const dida=didaReferenceParts();
    window.mountDidaActivities(profile,dida.reference,dida.seasonal);
    if(profile==='sofia'&&(document.getElementById('view-arsenal')?.classList.contains('active')||document.querySelector('[data-view-target="inbox"].active')))showView('home');
  }
  window.renderProfileViews=renderProfileViews;

  function showView(view){
    if(view==='career')view='fun';
    if(state.profile==='sofia'&&['arsenal','inbox'].includes(view))view='home';
    if(view==='inbox'&&!window.openBriefInbox())return;
    document.querySelectorAll('.brief-view').forEach(v=>v.classList.toggle('active',v.dataset.view===view));
    document.querySelectorAll('[data-view-target]').forEach(b=>{
      const active=b.dataset.viewTarget===view;
      b.classList.toggle('active',active);
      if(active)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');
    });
    const mobile=window.matchMedia('(max-width: 899px)').matches;
    const reducedMotion=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({top:0,behavior:mobile||reducedMotion?'auto':'smooth'});
  }
  window.showBriefView=showView;
  document.querySelectorAll('[data-view-target]').forEach(b=>b.addEventListener('click',()=>showView(b.dataset.viewTarget)));

  document.querySelectorAll('[data-profile]').forEach(b=>b.addEventListener('click',()=>{setTimeout(()=>showView('home'),0)}));
  if(state.data)renderProfileViews(state.data,state.profile);
})();
