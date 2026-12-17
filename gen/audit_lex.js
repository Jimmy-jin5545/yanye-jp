/* 词库体检：在页面里跑，返回 JSON 字符串。由 audit_lex.py 调用。 */
(()=>{
  const keys = Object.keys(GLOSS).sort(function(a, b){ return b.length - a.length; }).map(function(k){
    return k === 'はい' ? 'はい(?![ぁ-ゖ])' : k;
  });
  const re = new RegExp(keys.join('|'), 'g');
  const PUNCT = /[、。！？・…「」『』ー〜～\s0-9０-９A-Za-zａ-ｚ（）()『』【】]/g;
  const FORM_OK = ['原形','ます形','て形','た形','ない形','可能形','条件形','意志形','基本','過去','否定','て形','副词用法','修饰名词'];

  const out = { words: 0, exTotal: 0, byPos: {}, noEx: [], fewEx: [],
                gaps: [], gapSentences: 0, dups: [], targetMiss: [],
                formBad: [], formStats: {} };

  const seen = {};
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
    return '其他';
  };

  WORDS.forEach(function(w){
    const exs = EXBANK[w.k] || [];
    out.words++;
    const pos = posOf(w.pos);
    const b = out.byPos[pos] || (out.byPos[pos] = { n:0, ex:0, min:999, max:0, lackForm:0 });
    b.n++; b.ex += exs.length;
    if(exs.length < b.min) b.min = exs.length;
    if(exs.length > b.max) b.max = exs.length;
    if(!exs.length){ out.noEx.push(w.k); return; }
    if(exs.length < 6) out.fewEx.push(w.k + '(' + exs.length + ')');

    /* 形态分布 */
    const forms = {};
    exs.forEach(function(e){
      const f = e[2] || '无标签';
      forms[f] = (forms[f] || 0) + 1;
    });
    out.formStats[w.k] = forms;
    if(pos === '動詞'){
      /* 状态/瞬间动词不要求て形与た形 */
      const NO_CONJ = { '要る':1 };
      const need = NO_CONJ[w.k] ? { '原形':5, 'ます形':2, 'ない形':1 }
                                : { '原形':5, 'ます形':2, 'て形':2, 'た形':2, 'ない形':1 };
      const miss = [];
      Object.keys(need).forEach(function(f){ if((forms[f] || 0) < need[f]) miss.push(f + ' 缺' + (need[f] - (forms[f] || 0))); });
      if(miss.length) out.formBad.push(w.k + ' ' + miss.join('/'));
      /* 无意志动词不要求意志形（可能形/条件形仍要有一个） */
      const NO_WILL = { '有る':1, 'いる':1, 'できる':1, '分かる':1, '要る':1, '違う':1,
                        '増える':1, '減る':1, '変わる':1, '治る':1, '慣れる':1, '届く':1,
                        '始まる':1, '終わる':1, '咲く':1, '降る':1, '晴れる':1, '曇る':1,
                        '生まれる':1, '消える':1, '閉まる':1, '止まる':1, '割れる':1, '残る':1,
                        '死ぬ':1, '壊れる':1, '似合う':1, '気づく':1, '焦る':1, '匂う':1, '響く':1, '光る':1, '揺れる':1, '落ちる':1, '慌てる':1, '怒る':1, '驚く':1,
                        '決まる':1, '落ち着く':1, '持つ':1, '吹く':1,
                        '着く':1, '渡る':1, '疲れる':1, '鳴く':1, '無くす':1,
                        '入る':1, '並ぶ':1, '困る':1, '沸く':1, '過ぎる':1, '間違える':1, '見つかる':1, '空く':1, '破れる':1, '見える':1, '聞こえる':1, '足りる':1, '太る':1, '似る':1, '余る':1, '滑る':1, '混ざる':1, '助かる':1, '建つ':1, '悲しむ':1, '汚す':1, '遅刻する':1, '亡くなる':1, '折れる':1, '回る':1, '遅れる':1, '済む':1, '直る':1, '鳴る':1, '育つ':1, '抜ける':1, '亡くす':1, '冷める':1, '切れる':1, '焦げる':1, 'こぼす':1, '焼ける':1, '通じる':1, 'こぼれる':1, '転ぶ':1, '転がる':1, '生える':1, '枯れる':1, '散る':1, '止む':1, '濡れる':1, '渇く':1, '冷える':1, '温まる':1,};
      if(!NO_CONJ[w.k] && !(forms['可能形'] || forms['条件形'])) out.formBad.push(w.k + ' 缺可能形或条件形');
      if(!NO_WILL[w.k] && !forms['意志形']) out.formBad.push(w.k + ' 缺意志形');
    }

    exs.forEach(function(e){
      out.exTotal++;
      const t = e[0] || '';
      if(seen[t]) out.dups.push(t + ' 重现在 ' + seen[t] + ' 与 ' + w.k);
      else seen[t] = w.k;

      /* 目标词是否出现（变形宽松：只要句中有该词首字就算出现了） */
      const head = w.k.slice(0, 1);
      if(t.indexOf(w.k) < 0 && t.indexOf(head) < 0) out.targetMiss.push(w.k + ' | ' + t);

      /* 解释缺口 */
      re.lastIndex = 0;
      let last = 0, m, rest = '';
      while((m = re.exec(t))){
        rest += t.slice(last, m.index) + '\u0001';
        last = m.index + m[0].length;
      }
      rest += t.slice(last);
      const left = rest.split('\u0001').join('').replace(PUNCT, '');
      if(left.length >= 2){
        out.gapSentences++;
        if(out.gaps.length < 200) out.gaps.push(w.k + ' | ' + t + ' | 缺: ' + left);
      }
    });
  });

  return JSON.stringify(out);
})()
