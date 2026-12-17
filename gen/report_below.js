/* 列出仍未达标的词 */
(()=>{
  const TGT = { '動詞':13, 'い形容詞':11, 'な形容詞':9, '名詞':9, '副詞':6,
                '接続詞':6, '連体詞':6, '感嘆詞':6, '代名詞':6, '数詞':6,
                '慣用句':6, '助詞':6, '接尾辞':6, '感動詞':6 };
  const posOf = function(p){
    if(!p) return '未知';
    if(p.indexOf('動詞') === 0) return '動詞';
    if(p.indexOf('い形容詞') >= 0) return 'い形容詞';
    if(p.indexOf('な形容詞') >= 0) return 'な形容詞';
    if(p.indexOf('形容動詞') >= 0) return 'な形容詞';
    if(p.indexOf('形容詞') === 0) return p.indexOf('い') >= 0 ? 'い形容詞' : 'な形容詞';
    if(p.indexOf('代名詞') >= 0) return '代名詞';
    if(p.indexOf('名詞') >= 0) return '名詞';
    if(p.indexOf('副詞') === 0) return '副詞';
    if(p.indexOf('接続') === 0) return '接続詞';
    if(p.indexOf('連体') === 0) return '連体詞';
    if(p.indexOf('数詞') >= 0) return '数詞';
    if(p.indexOf('慣用句') >= 0) return '慣用句';
    if(p.indexOf('感嘆') === 0 || p.indexOf('感動') === 0) return '感動詞';
    if(p.indexOf('助詞') === 0) return '助詞';
    if(p.indexOf('接尾') === 0) return '接尾辞';
    return '其他';
  };
  const out = [];
  WORDS.forEach(function(w){
    const exs = EXBANK[w.k] || [];
    const pos = posOf(w.pos), t = TGT[pos] || 0;
    let nl = 0; exs.forEach(function(e){ if(!e[2]) nl++; });
    const ok = t > 0 && exs.length >= t && nl === 0;
    if(!ok) out.push(w.k + ' [' + pos + '/' + (w.lv || '?') + '] ' + exs.length + '/' + (t || '-') + ' 无标签' + nl + ' pos=' + w.pos);
  });
  return JSON.stringify(out);
})()
