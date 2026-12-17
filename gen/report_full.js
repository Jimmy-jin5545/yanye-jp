/* 全库进度统计 v3：补齐代词/数词/惯用句等词性 */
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
  const byPos = {}, unlabPos = {}, belowPos = {}, otherList = [];
  let exTotal = 0, unlabeled = 0, done = 0, total = 0, unlabWords = 0, needCnt = 0;
  WORDS.forEach(function(w){
    const exs = EXBANK[w.k] || [];
    const pos = posOf(w.pos);
    const t = TGT[pos] || 0;
    exTotal += exs.length;
    let nl = 0;
    exs.forEach(function(e){ if(!e[2]) nl++; });
    unlabeled += nl;
    const ok = t > 0 && exs.length >= t && nl === 0;
    total++; if(ok) done++; else needCnt++;
    if(nl){ unlabWords++; unlabPos[pos] = (unlabPos[pos] || 0) + 1; }
    if(!ok) belowPos[pos] = (belowPos[pos] || 0) + 1;
    const p = byPos[pos] || (byPos[pos] = { n:0, ok:0, ex:0, tgt:t });
    p.n++; if(ok) p.ok++; p.ex += exs.length;
    if((pos === '其他' || pos === '未知')) otherList.push(w.k + '/' + (w.pos || '-') + '/lv' + (w.lv || '?'));
  });
  return JSON.stringify({ total:total, done:done, need:needCnt, exTotal:exTotal,
    unlabeled:unlabeled, unlabWords:unlabWords, byPos:byPos,
    unlabPos:unlabPos, belowPos:belowPos, otherList:otherList });
})()
