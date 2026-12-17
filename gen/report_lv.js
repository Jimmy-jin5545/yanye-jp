/* 统计各等级词数与未达标清单 */
(()=>{
  const TGT = { '動詞':13, 'い形容詞':11, 'な形容詞':9, '名詞':9, '副詞':6, '接続詞':6, '連体詞':6, '感嘆詞':6 };
  const posOf = function(p){
    if(!p) return '未知';
    if(p.indexOf('動詞') === 0) return '動詞';
    if(p.indexOf('名詞') === 0) return '名詞';
    if(p.indexOf('い形容詞') >= 0) return 'い形容詞';
    if(p.indexOf('な形容詞') >= 0) return 'な形容詞';
    if(p.indexOf('形容動詞') >= 0) return 'な形容詞';
    if(p.indexOf('形容詞') === 0) return p.indexOf('い') >= 0 ? 'い形容詞' : 'な形容詞';
    if(p.indexOf('副詞') === 0) return '副詞';
    if(p.indexOf('接続') === 0) return '接続詞';
    if(p.indexOf('連体') === 0) return '連体詞';
    if(p.indexOf('感嘆') === 0) return '感嘆詞';
    return '其他';
  };
  const lv = {}, below = { N4:[], N5:[], N3:[] };
  WORDS.forEach(function(w){
    const exs = EXBANK[w.k] || [];
    const pos = posOf(w.pos), L = w.lv || '?';
    const t = TGT[pos] || 0;
    let nl = 0; exs.forEach(function(e){ if(!e[2]) nl++; });
    const ok = t > 0 && exs.length >= t && nl === 0;
    const b = lv[L] || (lv[L] = { n:0, ok:0, ex:0 });
    b.n++; if(ok) b.ok++; b.ex += exs.length;
    if(!ok && below[L]) below[L].push(w.k + '[' + pos + ']' + exs.length + '/' + (t || '-') + (nl ? ' 无标签' + nl : ''));
  });
  return JSON.stringify({ lv:lv, below:below });
})()
