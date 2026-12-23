"""For the tests: answers in the words of the saved profile ({goals:['lose'],train:['none'],...}) put into the open setup (W.O).
JS: ANS(d,answers[,step]) — d = window.__d; the step ('sum' unless given) is drawn. Whole first setups: FULL has every answer an adult needs."""
ANS="""window.ANS=(d,c,step)=>{const a={...c};if(a.goals){const g=a.goals.find(x=>['lose','lose_s','keep','gain','gain_s'].includes(x));Object.assign(a,{lose:{goal:'lose',rate:.5},lose_s:{goal:'lose',rate:.4},keep:{goal:'keep',rate:''},gain:{goal:'build',rate:.35},gain_s:{goal:'build',rate:.2}}[g]);delete a.goals}
 if(a.train){if(a.train.includes('none')){a.want='food';delete a.train}else a.want=a.want||'all'}Object.assign(d.W.O,a);d.W.step=step||'sum';d.render()};"""
FULL="{name:'x',age:'30',want:'all',goal:'keep',train:['gym'],lvl:'exp',prog:'ul',sex:'m',height:'180',weight:'80',act:1.38,nosp:'y',avoid:[],skip:['avoid','pain','cardio']}"
