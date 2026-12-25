// Ironbook meal-plan generator.
// Food-quality rules (fiber, saturated fat, processed food, protein meals): see docs/nutrition-sources.md
// Builds days from realistic dishes, then sets the grams of every food so the day hits
// the calorie, protein, carb and fat targets (exact coordinate-descent on a quadratic error),
// keeping each food inside a sensible portion range. Several candidate days are built and the
// closest one is kept.
(function(){
const FOODS=(window.FOODS||[]).map(([name,cat,kcal,p,c,f])=>({name,cat,kcal,p,c,f}));
const BY=Object.fromEntries(FOODS.map(f=>[f.name,f]));

/* ---------- food tags (for diet types) ---------- */
const has=(n,...w)=>w.some(x=>n.includes(x));
const PORK=n=>/^(Pork|Bacon|Ham, cooked|Salami|Pepperoni|Smoked sausage)/.test(n);
const DAIRY_X=['Whey protein','Whey isolate','Casein protein','Mass gainer','Protein pudding','Protein drink, ready','Protein pancake mix','Butter','Ghee','Milk chocolate','Latte','Chocolate milk, low-fat','Ice cream','Frozen yogurt','Pesto','Garlic sauce','Croissant','Brioche bun','Rice pudding','Muffin','Pancakes','Waffles','Cookies','Protein bar','Protein cookie','Mashed potatoes','Microwave popcorn, butter','Glazed curd snack bar'];
const EGG_X=['Eggs, whole','Egg whites','Egg yolk','Egg noodles, dry','Protein pancake mix','Pancakes','Waffles','Mayonnaise','Light mayonnaise','Brioche bun','Muffin','Cookies'];
const GLUTEN_X=['Oats','Oat bran','Muesli','Granola','Cornflakes','Wheat flour','White bread','Whole wheat bread','Rye bread','Dark rye bread','Toast bread','Bagel','Tortilla wrap','Pita bread','Croissant','Crispbread','Instant oatmeal, flavoured','Chocolate breakfast cereal','Bran flakes','English muffin','Brioche bun','Burger bun','Naan bread','Couscous, dry','Bulgur, dry','Pearl barley, dry','Semolina','Pasta, dry','Pasta, cooked','Whole wheat pasta, dry','Egg noodles, dry','Instant noodles, dry','Seitan','Soy sauce','Gnocchi','Protein pancake mix','Protein bar','Granola bar','Pretzels','Cookies','Donut','Muffin','Pancakes','Waffles','Protein cookie','Beer, lager','Kvass','Oat milk','Fish fingers','Crab sticks','Falafel','Plant-based burger patty'];
function tags(n){const f=BY[n]||{cat:''},t=new Set();
  if(f.cat==='Meat')t.add('meat');if(PORK(n))t.add('pork');if(f.cat==='Fish')t.add('fish');
  if((f.cat==='Eggs & dairy'&&!has(n,'Egg'))||DAIRY_X.includes(n))t.add('dairy');
  if(EGG_X.includes(n))t.add('egg');if(GLUTEN_X.includes(n))t.add('gluten');if(n==='Honey')t.add('honey');
  if(has(n,'Beer','wine'))t.add('alcohol');return t}
const TAGS=Object.fromEntries(FOODS.map(f=>[f.name,tags(f.name)]));

/* ---------- diet types ---------- */
// Each excludes some tags. Several can be combined.
const DIETS={
 all:{name:'Everything',desc:'No limits — meat, fish, dairy, all of it',no:[]},
 veg:{name:'Vegetarian',desc:'No meat or fish. Eggs and dairy are fine',no:['meat','fish']},
 vgn:{name:'Vegan',desc:'Only plants — no meat, fish, eggs, dairy or honey',no:['meat','fish','egg','dairy','honey']},
 pes:{name:'Pescatarian',desc:'Fish and seafood, but no meat',no:['meat']},
 df:{name:'No dairy / lactose-free',desc:'No milk, yogurt, cheese or whey',no:['dairy']},
 gf:{name:'Gluten-free',desc:'No wheat, rye, barley or regular oats',no:['gluten']},
 halal:{name:'Halal / no pork',desc:'No pork and no alcohol',no:['pork','alcohol']},
 lc:{name:'Low-carb',desc:'Fewer carbs, more protein and healthy fats',no:[],lc:true}};
const blocked=diet=>{const s=new Set();(diet||[]).forEach(d=>(DIETS[d]||{no:[]}).no.forEach(x=>s.add(x)));return s};
/* Generated plans use only popular, everyday foods. Everything else stays in the food search,
   it just never shows up in a generated plan. Plant proteins and plant milks only appear
   for vegetarian, vegan or dairy-free diets. */
const RARE=new Set(['Tempeh','Edamame','Chia seeds','Quinoa, dry','Bulgur, dry','Couscous, dry','Hake, raw','Pollock, raw','Tilapia, raw','Trout, raw','Tuna steak, raw','Mackerel, raw','Salsa','Asparagus','Brussels sprouts','Protein pancake mix','Protein pudding','Casein protein','Whey isolate','High-protein yogurt','Rice noodles, dry','Egg noodles, dry','Beef tenderloin, raw','Almond butter','Pumpkin seeds','Olives','Radish','Black beans, canned','Rapeseed oil']);
const PLANT=new Set(['Tofu, firm','Tofu, silken','Lentils, dry','Chickpeas, canned, drained','Hummus','Vegan protein powder','Soy milk, unsweetened','Oat milk']);
FOODS.forEach(f=>{if(RARE.has(f.name))TAGS[f.name].add('rare');if(PLANT.has(f.name))TAGS[f.name].add('plant')});
/* ---------- personal preferences: "what I don't eat", breakfast style, protein powder, 👍/👎 ---------- */
const AVOID={
 fish:{name:'Fish',test:(n,c)=>c==='Fish'&&!/Shrimp|Squid|Mussels|Crab/.test(n)},
 seafood:{name:'Seafood',test:n=>/Shrimp|Squid|Mussels|Crab/.test(n)},
 pork:{name:'Pork',test:n=>PORK(n)},
 beef:{name:'Beef',test:n=>/^(Beef|Roast beef|Corned beef|Veal)/.test(n)},
 poultry:{name:'Chicken & turkey',test:(n,c)=>c==='Meat'&&/Chicken|Turkey|Duck/.test(n)},
 eggs:{name:'Eggs',test:n=>/^Eggs?\b|Omelette/.test(n)},
 milk:{name:'Milk',test:n=>/^(Milk|Lactose-free milk|Kefir|Buttermilk|Chocolate milk|Latte)/.test(n)},
 curd:{name:'Curd & cottage cheese',test:n=>/Quark|Cottage cheese/.test(n)},
 mushrooms:{name:'Mushrooms',test:n=>n==='Mushrooms'},
 nuts:{name:'Nuts',test:(n,c)=>c==='Nuts & seeds'},
 avocado:{name:'Avocado',test:n=>n==='Avocado'}};
const BREAKFAST={porridge:'Porridge / oatmeal',eggs:'Eggs',yogurt:'Yogurt or curd',sandwich:'Sandwiches'};
let LIKE=new Set(),BSTYLE=[];
function prefBlocked(o){const s=genBlocked(o.diet);s.vgn=isVgn(o);
  (o.avoid||[]).forEach(k=>{const a=AVOID[k];if(a)FOODS.forEach(f=>{if(a.test(f.name,f.cat))s.add('name:'+f.name)})});
  (o.dislike||[]).forEach(n=>s.add('name:'+n));
  if(o.powder==='no')FOODS.forEach(f=>{if(f.cat==='Supplements')s.add('name:'+f.name)});
  return s}
function setPrefs(o){LIKE=new Set((o.like||[]).filter(n=>!(o.dislike||[]).includes(n)));BSTYLE=(o.breakfast||[]).filter(k=>BREAKFAST[k])}
const genBlocked=diet=>{const s=blocked(diet);s.add('rare');if(!(diet||[]).some(d=>['veg','vgn','df'].includes(d)))s.add('plant');return s};
/* vegans get their own dishes (VEG_POOL) and a few plant foods that other plans leave out */
const isVgn=o=>((o||{}).diet||[]).includes('vgn'),VGN_OK=new Set(['Tempeh','Edamame','Pumpkin seeds','Chia seeds','Black beans, canned','Couscous, dry','Bulgur, dry']);
const okFood=(n,bl)=>!!BY[n]&&!bl.has('name:'+n)&&![...TAGS[n]].some(t=>bl.has(t)&&!(t==='rare'&&bl.vgn&&VGN_OK.has(n)));

/* foods in a plan that the person does not eat now (diet, "what I don't eat", never again, no powder); what is merely never suggested does not count */
function notEaten(L,o){const s=prefBlocked(o);s.delete('rare');s.delete('plant');return [...new Set(L)].filter(n=>BY[n]&&!okFood(n,s))}

/* ---------- favourite food groups ---------- */
const FAV={
 chicken:['Chicken','Chicken breast, raw','Chicken thigh, skinless, raw','Turkey breast, raw','Turkey ham, deli'],
 beef:['Beef','Beef mince 5%, raw','Beef sirloin steak, raw','Beef mince 10%, raw'],
 pork:['Pork','Pork tenderloin, raw','Pork chop, raw'],
 fish:['Fish','Salmon, raw','Cod, raw','Tuna, canned in water','Trout, raw','Salmon, smoked','Pollock, raw','Shrimp, raw'],
 eggs:['Eggs','Eggs, whole','Egg whites'],
 dairy:['Yogurt & cottage cheese','Greek yogurt 0%','Skyr','Cottage cheese','Quark (curd cheese) 0.5%','Milk 1.5%'],
 plant:['Tofu & beans','Tofu, firm','Tempeh','Lentils, dry','Chickpeas, canned, drained','Black beans, canned','Edamame'],
 rice:['Rice','White rice, dry','Basmati rice, dry','Brown rice, dry','Jasmine rice, dry','Rice noodles, dry','Rice cakes'],
 potato:['Potatoes','Potatoes, raw','Sweet potato, raw'],
 pasta:['Pasta & noodles','Pasta, dry','Whole wheat pasta, dry','Egg noodles, dry'],
 grains:['Buckwheat & other grains','Buckwheat, dry','Quinoa, dry','Bulgur, dry','Couscous, dry','Pearl barley, dry'],
 oats:['Oats & cereal','Oats','Muesli','Granola'],
 bread:['Bread & wraps','Whole wheat bread','Rye bread','Dark rye bread','Tortilla wrap','Pita bread'],
 fruit:['Fruit & berries','Banana','Apple','Blueberries','Strawberries','Mixed berries, frozen','Orange','Kiwi','Mango'],
 nuts:['Nuts & peanut butter','Almonds','Walnuts','Cashews','Peanut butter','Almond butter','Mixed nuts'],
 shake:['Protein shakes','Whey protein','Whey isolate','Vegan protein powder','Casein protein','Protein pudding']};

/* ---------- dishes ----------
   item: [alternatives (first allowed one is used), min g, max g, role]
   role: p protein · c carb · v veg/fruit · f fat · x sauce/extra (not scaled)
   min/max are for a ~600 kcal meal (~300 kcal snack) and are scaled to the meal's size. */
const I=(alts,lo,hi,r)=>[Array.isArray(alts)?alts:[alts],lo,hi,r];
/* Every dish is something people actually cook: one main protein, one carb, a vegetable or fruit,
   and at most one fat. No condiments (soy sauce, syrups, honey) — nobody weighs those. */
const MILK=['Milk 1.5%','Soy milk, unsweetened','Oat milk'];
const YOG=['Greek yogurt 0%','Skyr','Quark (curd cheese) 0.5%','High-protein yogurt'];
const BERRY=['Blueberries','Mixed berries, frozen','Strawberries','Raspberries'];
const RICE=['White rice, dry','Basmati rice, dry','Jasmine rice, dry','Brown rice, dry'];
const OIL=['Olive oil','Rapeseed oil'];
const BREAD=['Whole wheat bread','Rye bread','Dark rye bread','Rice cakes'];
const B=[ // breakfasts
 // oatmeal with milk, fruit (protein powder stirred in is optional)
 [I('Oats',40,110,'c'),I(MILK,150,300,'p'),I(['Whey protein','Vegan protein powder'],0,35,'p'),I(['Banana','Apple','Blueberries'],60,150,'v'),I(['Peanut butter','Almond butter'],0,20,'f')],
 // scrambled eggs on bread with vegetables
 [I('Eggs, whole',100,200,'p'),I('Egg whites',0,150,'p'),I(BREAD,50,130,'c'),I(['Tomato','Cucumber','Bell pepper'],80,150,'v')],
 // yogurt with muesli and berries
 [I(YOG,170,400,'p'),I(['Muesli','Granola','Oats'],30,90,'c'),I(BERRY,80,160,'v'),I(['Walnuts','Almonds'],0,20,'f')],
 // curd cheese / cottage cheese sandwiches
 [I(['Cottage cheese','Quark (curd cheese) 0.5%'],150,300,'p'),I(BREAD,50,130,'c'),I(['Cucumber','Tomato','Radish'],80,150,'v')],
 // omelette with ham and toast
 [I('Eggs, whole',100,200,'p'),I(['Turkey ham, deli','Chicken ham, deli','Salmon, smoked'],0,90,'p'),I(['Whole wheat bread','Toast bread','Rye bread'],50,120,'c'),I(['Tomato','Spinach','Bell pepper'],60,130,'v')],
 // protein pancakes with yogurt and berries
 [I('Protein pancake mix',50,110,'c'),I(YOG,100,250,'p'),I(BERRY,80,150,'v')],
 // tofu scramble on bread
 [I('Tofu, firm',150,300,'p'),I(BREAD,50,130,'c'),I(['Spinach','Tomato','Mushrooms'],80,150,'v'),I(OIL,0,10,'f')],
 // vegan protein oatmeal
 [I('Oats',40,110,'c'),I(['Soy milk, unsweetened','Oat milk'],150,300,'p'),I('Vegan protein powder',15,40,'p'),I(BERRY,80,150,'v'),I('Peanut butter',0,20,'f')],
 // overnight oats
 [I('Oats',40,100,'c'),I(['Skyr','Greek yogurt 0%','High-protein yogurt'],150,300,'p'),I(BERRY,80,150,'v'),I('Chia seeds',0,15,'f')],
 // curd cheese with fruit and granola
 [I(['Quark (curd cheese) 0.5%','Cottage cheese'],150,300,'p'),I(['Banana','Peach','Pear','Kiwi'],100,200,'v'),I(['Granola','Muesli'],20,60,'c'),I(['Walnuts','Almonds'],0,20,'f')]];
B.forEach((t,i)=>t.style=['porridge','eggs','yogurt','sandwich','eggs','yogurt','sandwich','porridge','porridge','yogurt'][i]);
const M=[ // lunches & dinners
 // chicken, rice and vegetables
 [I(['Chicken breast, raw','Turkey breast, raw'],120,260,'p'),I(RICE,50,150,'c'),I(['Broccoli','Green beans','Mixed vegetables, frozen'],120,250,'v'),I(OIL,0,15,'f')],
 // pasta bolognese
 [I(['Beef mince 5%, raw','Turkey mince 7%, raw','Chicken mince, raw'],120,240,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],60,150,'c'),I('Tomato pasta sauce',80,180,'v'),I('Parmesan',0,20,'f')],
 // salmon, potatoes and green beans
 [I(['Salmon, raw','Trout, raw'],120,220,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,500,'c'),I(['Green beans','Asparagus','Broccoli'],120,250,'v')],
 // chicken wrap
 [I(['Chicken breast, raw','Turkey breast, raw'],100,230,'p'),I('Tortilla wrap',60,150,'c'),I(['Lettuce','Tomato','Bell pepper'],100,200,'v'),I(['Light mayonnaise','Hummus'],0,40,'f')],
 // steak, potatoes and vegetables
 [I(['Beef sirloin steak, raw','Beef tenderloin, raw'],120,240,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,500,'c'),I(['Mixed vegetables, frozen','Broccoli','Brussels sprouts'],120,250,'v'),I(OIL,0,15,'f')],
 // noodle stir-fry
 [I(['Chicken breast, raw','Turkey breast, raw','Shrimp, raw'],120,250,'p'),I(['Rice noodles, dry','Egg noodles, dry'],50,130,'c'),I('Stir-fry vegetable mix',150,300,'v'),I(OIL,0,15,'f')],
 // tuna pasta salad
 [I('Tuna, canned in water',100,200,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],60,140,'c'),I(['Sweetcorn, canned','Cucumber','Tomato'],80,180,'v'),I('Light mayonnaise',0,30,'f')],
 // pork or chicken with buckwheat / potatoes and a fresh salad
 [I(['Pork tenderloin, raw','Chicken breast, raw'],120,240,'p'),I(['Buckwheat, dry','Potatoes, raw'],50,140,'c'),I(['Cucumber','Tomato','Cabbage'],100,200,'v'),I(['Sour cream 20%','Olive oil'],0,25,'f')],
 // white fish, rice and vegetables
 [I(['Cod, raw','Pollock, raw','Hake, raw'],150,300,'p'),I(RICE,50,150,'c'),I(['Broccoli','Green beans','Spinach'],120,250,'v'),I(['Olive oil','Butter'],0,15,'f')],
 // shrimp with rice and vegetables
 [I('Shrimp, raw',120,260,'p'),I(RICE,50,150,'c'),I(['Zucchini','Bell pepper','Stir-fry vegetable mix'],150,300,'v'),I(OIL,0,15,'f')],
 // chicken with couscous / bulgur salad
 [I(['Chicken breast, raw','Turkey breast, raw'],120,240,'p'),I(['Couscous, dry','Bulgur, dry','Quinoa, dry'],50,130,'c'),I(['Cucumber','Tomato','Bell pepper'],150,250,'v'),I(['Feta','Olive oil'],0,30,'f')],
 // lentil curry with rice
 [I('Lentils, dry',60,130,'p'),I(RICE,30,110,'c'),I(['Cauliflower','Spinach','Carrot'],120,250,'v'),I(OIL,0,15,'f')],
 // tofu stir-fry with rice
 [I(['Tofu, firm','Tempeh'],150,320,'p'),I(RICE,50,150,'c'),I('Stir-fry vegetable mix',150,300,'v'),I(OIL,0,15,'f')],
 // chickpea couscous salad
 [I('Chickpeas, canned, drained',130,300,'p'),I(['Couscous, dry','Bulgur, dry','Quinoa, dry'],40,120,'c'),I(['Cucumber','Tomato','Bell pepper'],150,250,'v'),I(['Feta','Olive oil'],0,30,'f')],
 // tempeh with potatoes and broccoli
 [I('Tempeh',120,250,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,450,'c'),I(['Broccoli','Green beans'],120,250,'v'),I(OIL,0,15,'f')],
 // egg fried rice
 [I('Eggs, whole',100,200,'p'),I('Egg whites',0,150,'p'),I(RICE,50,130,'c'),I(['Mixed vegetables, frozen','Green peas, frozen'],100,220,'v'),I(OIL,0,10,'f')],
 // oven chicken thighs with potatoes and vegetables
 [I(['Chicken thigh, skinless, raw','Chicken breast, raw'],140,260,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,500,'c'),I(['Carrot','Zucchini','Cauliflower'],120,250,'v'),I(OIL,0,12,'f')],
 // burrito bowl
 [I(['Chicken breast, raw','Tofu, firm'],100,220,'p'),I('Black beans, canned',0,150,'p'),I(RICE,40,120,'c'),I(['Salsa','Tomato'],60,150,'v'),I('Avocado',0,60,'f')],
 // salmon rice bowl
 [I(['Salmon, raw','Tuna steak, raw'],120,220,'p'),I(RICE,50,130,'c'),I(['Cucumber','Edamame'],80,150,'v'),I('Avocado',0,60,'f')],
 // meat with buckwheat and mushrooms
 [I(['Turkey breast, raw','Chicken breast, raw','Beef sirloin steak, raw'],120,240,'p'),I(['Buckwheat, dry','Brown rice, dry'],50,130,'c'),I(['Mushrooms','Bell pepper'],120,250,'v'),I(OIL,0,15,'f')],
 // burger bowl
 [I(['Beef mince 5%, raw','Turkey mince 7%, raw'],120,220,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,450,'c'),I(['Lettuce','Tomato','Cucumber'],120,220,'v'),I(['Cheddar cheese','Light mayonnaise'],0,30,'f')],
 // cod, potatoes and cabbage salad
 [I(['Cod, raw','Pollock, raw','Hake, raw'],150,300,'p'),I('Potatoes, raw',200,500,'c'),I(['Cabbage','Carrot','Cucumber'],120,230,'v'),I(['Sour cream 20%','Olive oil'],0,25,'f')],
 // tuna rice bowl
 [I('Tuna, canned in water',100,200,'p'),I(RICE,50,130,'c'),I(['Cucumber','Sweetcorn, canned'],80,180,'v'),I(['Avocado','Light mayonnaise'],0,50,'f')]];
const SN=[ // snacks
 [I(YOG,150,350,'p'),I(BERRY,80,160,'v'),I('Granola',0,30,'c')],
 [I(['Cottage cheese','Quark (curd cheese) 0.5%'],150,300,'p'),I(['Banana','Apple','Peach','Blueberries'],80,160,'v')],
 [I(['Whey protein','Whey isolate','Vegan protein powder'],20,45,'p'),I(['Milk 1.5%','Soy milk, unsweetened'],0,300,'p'),I('Banana',60,140,'v')],
 [I(['Skyr','Greek yogurt 0%'],150,300,'p'),I(['Muesli','Granola'],20,60,'c')],
 [I(BREAD,25,80,'c'),I(['Turkey ham, deli','Chicken ham, deli'],50,150,'p'),I(['Cucumber','Tomato'],50,120,'v')],
 [I('Protein pudding',150,250,'p'),I(BERRY,50,150,'v')],
 [I('Eggs, whole',50,150,'p'),I(['Rice cakes','Rye bread'],20,70,'c'),I(['Cucumber','Tomato'],50,120,'v')],
 [I('Hummus',40,100,'f'),I(['Carrot','Bell pepper','Cucumber'],100,200,'v'),I(['Pita bread','Rice cakes'],25,80,'c')],
 [I(['Apple','Banana','Orange'],100,200,'v'),I(['Almonds','Walnuts','Cashews','Mixed nuts'],15,35,'f')],
 [I('Tuna, canned in water',60,140,'p'),I('Rice cakes',20,60,'c'),I(['Cucumber','Tomato'],60,120,'v')],
 [I('Tortilla wrap',30,70,'c'),I(['Turkey ham, deli','Chicken ham, deli'],50,120,'p'),I(['Lettuce','Bell pepper','Cucumber'],40,100,'v')],
 [I(['Kefir 2.5%','Natural yogurt 2%'],200,400,'p'),I(['Banana','Mixed berries, frozen'],80,150,'v')],
 [I('Rice cakes',20,50,'c'),I('Peanut butter',10,30,'f'),I('Banana',80,130,'v')],
 // plant-based snacks (only used for vegetarian / vegan / dairy-free diets)
 [I('Hummus',60,120,'p'),I(['Carrot','Bell pepper','Cucumber'],100,200,'v'),I(['Pita bread','Rice cakes'],25,80,'c')],
 [I('Soy milk, unsweetened',250,400,'p'),I(['Banana','Apple'],100,160,'v'),I(['Almonds','Walnuts'],0,25,'f')]];
// evening snack: slow-digesting protein before sleep (ISSN: 30–40 g casein pre-sleep)
const EV=[
 [I(['Quark (curd cheese) 0.5%','Cottage cheese'],200,350,'p'),I(BERRY,60,130,'v'),I(['Walnuts','Almonds'],0,20,'f')],
 [I('Casein protein',25,45,'p'),I(['Milk 1.5%','Soy milk, unsweetened'],0,250,'p')],
 [I(['Skyr','Greek yogurt 0%'],200,350,'p'),I(['Kiwi','Mixed berries, frozen'],60,130,'v'),I('Peanut butter',0,15,'f')],
 [I('Vegan protein powder',25,45,'p'),I('Soy milk, unsweetened',200,300,'p'),I('Peanut butter',0,15,'f')]];

/* ---------- meal structure ---------- */
/* Training days: a pre-workout meal (1–2 h before: lean protein + easy carbs, little fat) and a
   post-workout meal (protein + carbs). With 5–6 meals the post-workout slot is its own small meal
   (shake or yogurt bowl); with 3–4 meals dinner is the post-workout meal. */
const SHARES={1:[1],2:[.45,.55],3:[.28,.36,.36],4:[.25,.3,.15,.3],5:[.22,.12,.27,.12,.27],6:[.2,.1,.23,.12,.23,.12]};
const SHARES_T={4:[.24,.3,.16,.3],5:[.22,.27,.13,.11,.27],6:[.19,.1,.24,.12,.11,.24]};
const KINDS={1:['M'],2:['M','M'],3:['B','M','M'],4:['B','M','S','M'],5:['B','S','M','S','M'],6:['B','S','M','S','M','S']};
const KINDS_T={5:['B','M','S','S','M'],6:['B','S','M','S','S','M']};
function names(n,train){const T=train?{1:['Main meal'],2:['Meal 1','Meal 2'],3:['Breakfast','Lunch','Dinner'],4:['Breakfast','Lunch','Pre-workout','Dinner'],
  5:['Breakfast','Lunch','Pre-workout','Post-workout','Dinner'],6:['Breakfast','Snack','Lunch','Pre-workout','Post-workout','Dinner']}
  :{1:['Main meal'],2:['Meal 1','Meal 2'],3:['Breakfast','Lunch','Dinner'],4:['Breakfast','Lunch','Snack','Dinner'],
  5:['Breakfast','Snack','Lunch','Snack 2','Dinner'],6:['Breakfast','Snack','Lunch','Snack 2','Dinner','Evening snack']};return T[n]}
function shares(n,train){if(train&&SHARES_T[n])return SHARES_T[n];if(SHARES[n])return SHARES[n];const k=[];for(let i=0;i<n;i++){k.push(i===0?'B':i%2?'S':'M');}const w=k.map(x=>x==='S'?.6:1),t=w.reduce((a,b)=>a+b,0);return w.map(x=>x/t)}
function kinds(n,train){if(train&&KINDS_T[n])return KINDS_T[n];if(KINDS[n])return KINDS[n];return Array.from({length:n},(_,i)=>i===0?'B':i%2?'S':'M')}

/* ---------- build a dish from a template ---------- */
const RANGE_STEP={f:5};
/* fiber, g per 100 g (raw/dry), estimated from USDA-type values; animal foods have none */
const FIB={'Almond butter':10,'Almond milk, unsweetened':.3,'Almonds':12.5,'Apple':2.4,'Asparagus':2.1,'Avocado':6.7,'Banana':2.6,'Basmati rice, dry':1,'Bell pepper':2.1,'Black beans, canned':7,'Blueberries':2.4,'Broccoli':2.6,'Brown rice, dry':3.5,'Brussels sprouts':3.8,'Buckwheat, dry':10,'Bulgur, dry':12.5,'Cabbage':2.5,'Carrot':2.8,'Cashews':3.3,'Cauliflower':2,'Chia seeds':34,'Chickpeas, canned, drained':6.5,'Couscous, dry':5,'Cucumber':.5,'Dark rye bread':7,'Edamame':5,'Egg noodles, dry':3.3,'Granola':7,'Green beans':2.7,'Green peas, frozen':5,'Hummus':6,'Kale':4,'Lentils, dry':10.7,'Lettuce':1.3,'Mandarin':1.8,'Mango':1.6,'Millet, dry':8.5,'Mixed berries, frozen':4,'Mixed nuts':7,'Mixed vegetables, frozen':4,'Muesli':8,'Mushrooms':1,'Oat milk':.8,'Oats':10,'Olives':3.2,'Onion':1.7,'Orange':2.4,'Pasta, dry':3.2,'Peach':1.5,'Peanut butter':6,'Pearl barley, dry':15.6,'Pineapple':1.4,'Pita bread':2.2,'Potatoes, raw':2.2,'Protein pancake mix':4,'Pumpkin seeds':6,'Quinoa, dry':7,'Raspberries':6.5,'Rice cakes':3.5,'Rice noodles, dry':1.6,'Rye bread':6,'Salsa':1.6,'Soy milk, unsweetened':.6,'Soy sauce':.8,'Spinach':2.2,'Stir-fry vegetable mix':2.5,'Strawberries':2,'Sweet chili sauce':.5,'Sweet potato, raw':3,'Sweetcorn, canned':2.4,'Tempeh':5,'Tofu, firm':2,'Tofu, silken':.3,'Tomato':1.2,'Tomato pasta sauce':1.8,'Tortilla wrap':3.5,'Vegan protein powder':5,'Walnuts':6.7,'White rice, dry':1.3,'Jasmine rice, dry':1,'Whole wheat bread':7,'Whole wheat pasta, dry':9,'Zucchini':1,'Toast bread':2.5,'Honey':.2,'Jam':1,'Kiwi':3,'Gouda cheese':0};
FOODS.forEach(f=>f.fib=FIB[f.name]||0);
/* saturated fat, g per 100 g (USDA-type typical values); foods not listed: a usual share of their fat */
const SATF={'Butter':51,'Ghee':60,'Olive oil':14,'Rapeseed oil':7,'Salmon, raw':3.1,'Salmon, smoked':.9,'Beef mince 5%, raw':2.2,'Beef mince 10%, raw':4,'Beef sirloin steak, raw':2.5,'Pork tenderloin, raw':1.2,'Chicken breast, raw':.6,'Chicken thigh, skinless, raw':1.1,'Turkey breast, raw':.4,'Turkey mince 7%, raw':1.9,'Eggs, whole':3.1,'Egg whites':0,'Cheddar cheese':19,'Parmesan':17,'Feta':14,'Sour cream 20%':12,'Milk 1.5%':1,'Chocolate milk, low-fat':.7,'Kefir 2.5%':1.6,'Natural yogurt 2%':1.3,'Peanut butter':10,'Almond butter':4.5,'Almonds':3.8,'Walnuts':6,'Cashews':8,'Mixed nuts':7,'Pumpkin seeds':8.7,'Light mayonnaise':2.5,'Avocado':2.1,'Olives':2,'Hummus':1.4,'Oats':1.2,'Granola':2.5,'Tofu, firm':1.3};
const SATSHARE={'Meat':.36,'Fish':.22,'Eggs & dairy':.62,'Oils & fats':.2,'Snacks & sweets':.45,'Meals & fast food':.38,'Supplements':.4};
FOODS.forEach(f=>f.sat=Math.min(f.f,SATF[f.name]!=null?SATF[f.name]:f.f*(SATSHARE[f.cat]||.17)));
/* free (added) sugar, g per 100 g, rough label-type values. Sugar inside whole fruit, vegetables and plain milk does not count;
   juice, honey, syrup and sweetened foods do. Foods not listed: a usual share of their carbs. */
const FREES={'Granola':18,'Muesli':6,'Chocolate milk, low-fat':5,'Cornflakes':8,'Oat milk':3.5,'Tomato pasta sauce':4,'Light mayonnaise':4,'Sweetcorn, canned':3,'Toast bread':4,'White bread':3,'Whole wheat bread':3,'Rye bread':2,'Dark rye bread':3,'Tortilla wrap':2,'Turkey ham, deli':1,'Chicken ham, deli':1,'Peanut butter':3,'Whey protein':3,'Vegan protein powder':2,'Protein pudding':3,'Fruit yogurt':9,'Honey':82,'Jam':55,'Soy milk, unsweetened':0,'Almond milk, unsweetened':0,'Coffee, black':0,'Latte':0,'Cola zero':0,'Beer, lager':0,'Red wine':0,'Creatine':0};
const FREESHARE={'Snacks & sweets':.5,'Drinks':1,'Sauces & sweeteners':.6,'Supplements':.25,'Meals & fast food':.08};
FOODS.forEach(f=>f.fs=Math.min(f.c,FREES[f.name]!=null?FREES[f.name]:f.c*(FREESHARE[f.cat]||0)));
/* more processed foods: fine now and then, but they should not carry the day */
const PROCD=new Set(['Turkey ham, deli','Chicken ham, deli','Granola','Cornflakes','Chocolate milk, low-fat','Light mayonnaise','White bread','Toast bread','Tomato pasta sauce']);
const isFV=f=>f.cat==='Fruit'||f.cat==='Vegetables';
const fiberOf=(name,g)=>(FIB[name]||0)*g/100;
const FRUIT=new Set(FOODS.filter(f=>f.cat==='Fruit').map(f=>f.name));
// absolute most of one food in one meal, whatever the calories
const CAP=(n,mode)=>{const f=BY[n]||{},c=f.cat,cut=mode==='cut';
  if(/oil|Ghee|Butter$|^Butter/.test(n)&&c==='Oils & fats')return cut?12:mode==='lc'?35:25;if(/butter$/.test(n))return cut?20:40;if(c==='Nuts & seeds')return cut?25:50;
  if(/Mayonnaise|mayonnaise|sauce|Salsa|Hummus/.test(n))return 80;if(/Honey|syrup|Jam/.test(n))return 25;if(c==='Supplements')return /pudding|ready/.test(n)?300:50;
  if(/Parmesan|Feta|Gouda|Cheddar|Mozzarella/.test(n))return cut?35:60;if(n==='Avocado')return cut?80:150;if(/Potatoes|Sweet potato/.test(n))return 600;
  if(n==='Soy chunks, dry')return 80;if(/, dry$/.test(n))return mode==='bulk'?230:180;if(n==='Eggs, whole')return 250;if(c==='Meat'||c==='Fish')return 350;if(/Tofu|Tempeh/.test(n))return 350;
  if(n==='Seitan')return 300;if(n==='Edamame')return 250;if(n==='Rice cakes')return mode==='bulk'?80:60;if(/bread|wrap|Pita/.test(n))return 160;return 450};
const LC_FAT={M:[['Avocado','Olives','Cheddar cheese'],0,60,'f'],B:[['Almonds','Walnuts','Mixed nuts','Pumpkin seeds'],0,35,'f']};
/* pre-workout: lean protein + easy carbs, little fat (Nippard: ~0.5 g/kg protein, 1–1.5 g/kg carbs; Israetel: ~1/8 of the day, protein:carbs ≈ 1:3) */
const PW=[
 [I(['Chicken breast, raw','Turkey breast, raw'],70,170,'p'),I(['Jasmine rice, dry','White rice, dry','Basmati rice, dry'],40,120,'c'),I(['Cucumber','Tomato','Bell pepper'],60,150,'v')],
 [I(['Turkey ham, deli','Chicken ham, deli'],50,130,'p'),I(['Whole wheat bread','Toast bread','Rice cakes'],40,110,'c'),I(['Tomato','Cucumber'],50,120,'v')],
 [I(['Whey protein','Whey isolate','Vegan protein powder'],20,40,'p'),I('Oats',40,100,'c'),I(['Banana','Blueberries','Mixed berries, frozen'],80,160,'v'),I(['Milk 1.5%','Soy milk, unsweetened','Oat milk'],0,250,'p')],
 [I(['Skyr','Greek yogurt 0%','Quark (curd cheese) 0.5%'],150,320,'p'),I(['Granola','Muesli','Oats'],30,80,'c'),I(['Banana','Blueberries','Strawberries'],80,160,'v')],
 [I('Tofu, firm',120,260,'p'),I(['Jasmine rice, dry','White rice, dry'],40,120,'c'),I(['Stir-fry vegetable mix','Bell pepper'],80,180,'v')]];
/* pre-cardio: mostly easy carbs, some protein, little fat and fibre (ACSM/AND: 1–4 g/kg carbs 1–4 h before) */
const PWC=[
 [I('Oats',40,100,'c'),I(['Milk 1.5%','Soy milk, unsweetened','Oat milk'],150,300,'p'),I('Banana',80,150,'v')],
 [I(['Toast bread','White bread','Rice cakes'],50,120,'c'),I(['Turkey ham, deli','Chicken ham, deli'],0,80,'p'),I('Banana',80,150,'v')],
 [I(['Skyr','Greek yogurt 0%','Natural yogurt 2%'],120,250,'p'),I(['Granola','Muesli','Cornflakes'],40,90,'c'),I(['Banana','Blueberries'],80,150,'v')],
 [I(['Chicken breast, raw','Turkey breast, raw'],60,130,'p'),I(['White rice, dry','Jasmine rice, dry','Pasta, dry'],60,130,'c'),I(['Cucumber','Tomato'],50,120,'v')]];
/* post-workout (gym): ~0.4–0.5 g/kg protein + carbs. A whey shake with a banana is the classic; yogurt bowl or a sandwich otherwise.
   (ISSN 2017: 20–40 g protein; Helms/Aragon: 0.4–0.5 g/kg before and after training) */
const SHAKE=t=>t.some(([alts,lo])=>lo>0&&alts.some(a=>/protein$/.test(a)&&(BY[a]||{}).cat==='Supplements'));
const POSTG=[
 [I(['Whey protein','Vegan protein powder'],25,40,'p'),I(['Milk 1.5%','Soy milk, unsweetened'],0,300,'p'),I('Banana',80,150,'v')],
 [I(['Whey protein','Vegan protein powder'],25,40,'p'),I(['Milk 1.5%','Soy milk, unsweetened'],150,300,'p'),I('Oats',0,60,'c'),I(['Banana','Blueberries'],80,150,'v')],
 [I(['Skyr','Greek yogurt 0%','Quark (curd cheese) 0.5%'],200,350,'p'),I(['Granola','Muesli'],30,80,'c'),I(['Banana','Blueberries','Strawberries'],80,150,'v')],
 [I(['Turkey ham, deli','Chicken ham, deli'],80,150,'p'),I(['Whole wheat bread','Toast bread','Rye bread'],50,120,'c'),I(['Tomato','Cucumber'],50,120,'v')]];
/* after cardio: carbs first, protein too (carbs:protein ≈ 3:1; chocolate milk is the classic runners' recovery drink) */
const POSTC=[
 [I('Chocolate milk, low-fat',300,500,'p'),I('Banana',80,150,'v')],
 [I(['Skyr','Greek yogurt 0%','Natural yogurt 2%'],150,300,'p'),I(['Granola','Muesli'],40,90,'c'),I(['Banana','Blueberries','Mixed berries, frozen'],80,150,'v')],
 [I(['Whey protein','Vegan protein powder'],20,30,'p'),I(['Milk 1.5%','Soy milk, unsweetened','Oat milk'],200,350,'p'),I('Banana',100,150,'v'),I('Oats',0,60,'c')],
 [I('Kefir 2.5%',300,500,'p'),I('Banana',80,150,'v'),I('Muesli',0,50,'c')]];
/* ---------- vegan dishes ----------
   Used only when the diet is vegan, instead of the lists above, so nobody else's plans change.
   Protein comes from tofu, soy chunks (soy mince), seitan, tempeh, edamame, legumes and soy milk; same rules: real dishes, no condiments.
   SOYM: soy milk first, because oat milk has almost no protein; oat milk only when the person does not have soy milk. */
const SOYM=Object.assign(['Soy milk, unsweetened','Oat milk'],{first:true}),VP='Vegan protein powder',FRESH=['Cucumber','Tomato','Bell pepper'],SEED=['Peanut butter','Pumpkin seeds','Walnuts'],TOAST=['Whole wheat bread','Toast bread','Rice cakes'];
const VB=[
 // oatmeal with soy milk, protein powder and berries
 [I('Oats',40,110,'c'),I(SOYM,150,350,'p'),I(VP,15,45,'p'),I(BERRY,80,150,'v'),I(SEED,0,20,'f')],
 // oatmeal with soy milk, fruit and seeds
 [I('Oats',40,110,'c'),I(SOYM,200,400,'p'),I(['Banana','Apple','Blueberries'],80,150,'v'),I(SEED,0,30,'f')],
 // tofu scramble on bread
 [I('Tofu, firm',150,300,'p'),I(BREAD,40,130,'c'),I(['Spinach','Tomato','Mushrooms','Bell pepper'],80,150,'v'),I(OIL,0,10,'f')],
 // tofu scramble with potatoes
 [I('Tofu, firm',150,300,'p'),I('Potatoes, raw',150,350,'c'),I(['Bell pepper','Spinach','Mushrooms'],80,150,'v'),I(OIL,0,10,'f')],
 // tofu and hummus sandwiches
 [I(BREAD,50,130,'c'),I('Tofu, firm',100,220,'p'),I('Hummus',0,50,'f'),I(['Tomato','Cucumber'],80,150,'v')],
 // peanut butter and banana toast with a glass of soy milk
 [I(TOAST,40,120,'c'),I(SOYM,250,400,'p'),I('Peanut butter',15,35,'f'),I('Banana',80,130,'v')],
 // overnight oats with chia
 [I('Oats',40,100,'c'),I(SOYM,200,350,'p'),I(VP,0,40,'p'),I(BERRY,80,150,'v'),I('Chia seeds',10,20,'f')],
 // muesli with soy milk
 [I('Muesli',40,100,'c'),I(SOYM,250,400,'p'),I(BERRY,80,150,'v'),I(['Pumpkin seeds','Walnuts'],0,25,'f')]];
VB.forEach((t,i)=>t.style=['porridge','porridge','sandwich','eggs','sandwich','sandwich','porridge','yogurt'][i]);
const VM=[
 // tofu stir-fry with rice
 [I('Tofu, firm',150,320,'p'),I(RICE,40,140,'c'),I('Stir-fry vegetable mix',150,300,'v'),I(OIL,0,15,'f')],
 // soy mince bolognese
 [I('Soy chunks, dry',40,90,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],40,140,'c'),I('Tomato pasta sauce',80,180,'v'),I(['Zucchini','Carrot','Mushrooms'],80,150,'v'),I(OIL,0,15,'f')],
 // lentil bolognese
 [I('Lentils, dry',60,130,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],30,110,'c'),I('Tomato pasta sauce',80,180,'v'),I(['Carrot','Zucchini'],80,150,'v'),I(OIL,0,15,'f')],
 // lentil and tofu curry with rice
 [I('Lentils, dry',40,100,'p'),I('Tofu, firm',0,200,'p'),I(RICE,30,110,'c'),I(['Cauliflower','Spinach','Carrot'],120,250,'v'),I(OIL,0,15,'f')],
 // chickpea and tofu curry with rice
 [I('Chickpeas, canned, drained',100,250,'p'),I('Tofu, firm',0,200,'p'),I(RICE,30,110,'c'),I(['Spinach','Cauliflower','Tomato'],120,250,'v'),I(OIL,0,15,'f')],
 // chili with soy mince, beans and rice
 [I('Soy chunks, dry',30,70,'p'),I(['Kidney beans, canned','Black beans, canned'],80,200,'p'),I(RICE,30,110,'c'),I(['Tomato','Bell pepper'],150,250,'v'),I(OIL,0,15,'f')],
 // soy chunk stew with potatoes
 [I('Soy chunks, dry',40,90,'p'),I('Potatoes, raw',150,450,'c'),I(['Carrot','Cauliflower','Mushrooms'],120,250,'v'),I(OIL,0,15,'f')],
 // burrito bowl
 [I('Tofu, firm',120,260,'p'),I('Black beans, canned',80,180,'p'),I(RICE,30,110,'c'),I(['Tomato','Bell pepper'],80,180,'v'),I('Avocado',0,60,'f')],
 // baked tofu, potatoes and vegetables
 [I('Tofu, firm',150,320,'p'),I(['Potatoes, raw','Sweet potato, raw'],150,450,'c'),I(['Broccoli','Green beans','Mixed vegetables, frozen'],120,250,'v'),I(OIL,0,12,'f')],
 // buckwheat with tofu and mushrooms
 [I('Tofu, firm',150,320,'p'),I('Buckwheat, dry',40,130,'c'),I(['Mushrooms','Bell pepper'],120,250,'v'),I(OIL,0,12,'f')],
 // buckwheat with soy chunks and vegetables
 [I('Soy chunks, dry',40,90,'p'),I('Buckwheat, dry',40,130,'c'),I(['Mushrooms','Carrot','Cabbage'],120,250,'v'),I(OIL,0,15,'f')],
 // seitan stir-fry with rice
 [I('Seitan',120,260,'p'),I(RICE,40,140,'c'),I(['Stir-fry vegetable mix','Broccoli'],150,300,'v'),I(OIL,0,15,'f')],
 // seitan with potatoes and vegetables
 [I('Seitan',120,260,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,500,'c'),I(['Green beans','Broccoli','Mixed vegetables, frozen'],120,250,'v'),I(OIL,0,15,'f')],
 // tofu wrap with hummus
 [I('Tofu, firm',130,280,'p'),I('Tortilla wrap',60,140,'c'),I(['Lettuce','Tomato','Bell pepper'],100,200,'v'),I('Hummus',0,50,'f')],
 // chickpea couscous salad with tofu
 [I('Chickpeas, canned, drained',100,250,'p'),I('Tofu, firm',0,180,'p'),I(['Couscous, dry','Bulgur, dry'],30,110,'c'),I(FRESH,150,250,'v'),I('Olive oil',0,15,'f')],
 // rice bowl with tofu and edamame
 [I('Tofu, firm',100,240,'p'),I('Edamame',80,180,'p'),I(RICE,40,120,'c'),I(['Cucumber','Carrot'],100,200,'v'),I('Avocado',0,60,'f')],
 // tempeh with rice or potatoes and vegetables
 [I('Tempeh',120,250,'p'),I(['Basmati rice, dry','White rice, dry'],40,130,'c'),I(['Broccoli','Green beans','Stir-fry vegetable mix'],120,250,'v')],
 // pasta with tofu, tomato sauce and spinach
 [I('Tofu, firm',130,280,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],40,130,'c'),I('Tomato pasta sauce',80,180,'v'),I('Spinach',80,150,'v')]];
const VSN=[
 // soy shake with banana
 [I(VP,20,45,'p'),I(SOYM,150,300,'p'),I('Banana',60,140,'v')],
 // hummus with vegetables and pita
 [I('Hummus',60,120,'p'),I(['Carrot','Bell pepper','Cucumber'],100,200,'v'),I(['Pita bread','Rice cakes'],25,80,'c')],
 // edamame with vegetables
 [I('Edamame',120,250,'p'),I(['Cucumber','Carrot','Bell pepper'],80,160,'v'),I('Rice cakes',0,40,'c')],
 // tofu sandwich
 [I(BREAD,25,80,'c'),I('Tofu, firm',80,200,'p'),I(['Cucumber','Tomato'],50,120,'v')],
 // apple with peanut butter and a glass of soy milk
 [I('Apple',100,180,'v'),I('Peanut butter',10,30,'f'),I(SOYM,200,350,'p')],
 // rice cakes with peanut butter and a glass of soy milk
 [I('Rice cakes',15,45,'c'),I('Peanut butter',10,30,'f'),I(SOYM,200,350,'p'),I('Banana',0,120,'v')],
 // fruit and nuts
 [I(['Apple','Banana','Orange'],100,200,'v'),I(['Almonds','Walnuts','Cashews','Pumpkin seeds'],15,35,'f')]];
const VEV=[
 // soy shake
 [I(VP,25,45,'p'),I(SOYM,200,300,'p'),I('Peanut butter',0,15,'f')],
 // edamame with vegetables
 [I('Edamame',120,250,'p'),I(['Cucumber','Carrot'],60,130,'v')],
 // toast with peanut butter and a glass of soy milk
 [I(TOAST,20,60,'c'),I('Peanut butter',10,25,'f'),I(SOYM,250,400,'p')],
 // tofu sandwich
 [I(BREAD,20,60,'c'),I('Tofu, firm',80,200,'p'),I(['Cucumber','Tomato'],50,120,'v')]];
const VPW=[ // before the gym: protein and easy carbs, little fat
 [I(VP,20,40,'p'),I('Oats',40,100,'c'),I(['Banana','Blueberries','Mixed berries, frozen'],80,160,'v'),I(SOYM,0,250,'p')],
 [I('Tofu, firm',120,260,'p'),I(['Jasmine rice, dry','White rice, dry'],40,120,'c'),I(['Stir-fry vegetable mix','Bell pepper'],80,180,'v')],
 [I('Seitan',80,180,'p'),I(['Jasmine rice, dry','White rice, dry'],40,120,'c'),I(FRESH,60,150,'v')],
 [I('Tofu, firm',80,180,'p'),I(TOAST,40,110,'c'),I(['Tomato','Cucumber'],50,120,'v')]];
const VPWC=[ // before cardio: mostly easy carbs
 [I('Oats',40,100,'c'),I(SOYM,150,300,'p'),I('Banana',80,150,'v')],
 [I(TOAST,50,120,'c'),I(SOYM,150,300,'p'),I('Banana',80,150,'v')],
 [I('Tofu, firm',70,160,'p'),I(['White rice, dry','Jasmine rice, dry','Pasta, dry'],60,130,'c'),I(['Cucumber','Tomato'],50,120,'v')]];
const VPOSTG=[ // after the gym
 [I(VP,25,45,'p'),I(SOYM,150,300,'p'),I('Banana',80,150,'v')],
 [I(VP,25,45,'p'),I(SOYM,150,300,'p'),I('Oats',0,60,'c'),I(['Banana','Blueberries'],80,150,'v')],
 [I('Tofu, firm',100,220,'p'),I(TOAST,40,110,'c'),I(['Tomato','Cucumber'],50,120,'v')],
 [I('Seitan',80,170,'p'),I(['Whole wheat bread','Toast bread','Rye bread'],40,110,'c'),I(['Tomato','Cucumber'],50,120,'v')]];
const VPOSTC=[ // after cardio: carbs first
 [I(VP,20,40,'p'),I(SOYM,200,350,'p'),I('Banana',100,150,'v'),I('Oats',0,60,'c')],
 [I(SOYM,300,500,'p'),I('Muesli',30,80,'c'),I('Banana',80,150,'v')],
 [I('Tofu, firm',80,180,'p'),I(TOAST,50,120,'c'),I(['Tomato','Cucumber'],50,120,'v')]];
const VEG_POOL={B:VB,M:VM,S:VSN,PW:VPW,PWC:VPWC,QG:VPOSTG,QC:VPOSTC,E:VEV},ANY_POOL={B,M,S:SN,PW,PWC,QG:POSTG,QC:POSTC,E:EV},poolsOf=o=>isVgn(o)?VEG_POOL:ANY_POOL;
const ONCE=n=>(BY[n]||{}).cat==='Supplements';
const dens=n=>(BY[n]||{kcal:0}).kcal;
let PLO=1; // smaller minimum protein portions when the day's protein target is modest (e.g. not training)
function realise(tpl,bl,lc,scale,any,dayUsed,mode){const out=[];dayUsed=dayUsed||new Map();
  for(const [alts,lo,hi,role] of tpl){let ok=alts.filter(n=>okFood(n,bl)&&!(ONCE(n)&&dayUsed.get(n)));if(alts.first)ok=ok.slice(0,1);
    if(!ok.length){if(lo>0)return null;continue}
    const fresh=ok.filter(n=>!dayUsed.get(n)||role==='f');if(fresh.length)ok=fresh;else if(lo===0)continue;
    // cutting: more filling, less dense choices (potatoes over rice, lean over fatty); bulking: denser choices
    if(lc&&role==='p')mode='bulk';
    let name;if((mode==='cut'||mode==='bulk')&&(role==='c'||role==='p')&&ok.length>1&&Math.random()<.7){const srt=ok.slice().sort((a,b)=>dens(a)-dens(b));name=mode==='cut'?srt[0]:srt[srt.length-1]}
    else name=ok[Math.random()<.65?0:Math.floor(Math.random()*ok.length)];
    if((role==='c'||role==='v')&&mode!=='bulk'&&!lc&&ok.length>1&&Math.random()<.4)name=ok.reduce((a,b)=>(BY[b].fib||0)/(dens(b)||1)>(BY[a].fib||0)/(dens(a)||1)?b:a);
    {const lk=ok.filter(n=>LIKE.has(n));if(lk.length&&!lk.includes(name)&&Math.random()<.75)name=lk[Math.floor(Math.random()*lk.length)]}
    const sc=role==='f'&&mode==='cut'?Math.sqrt(scale):scale;
    let l=lo*Math.min(1,sc)*(role==='p'&&BY[name].cat!=='Supplements'?PLO:1),h=hi*Math.max(1,sc);if(lc&&role==='c'){l=0;h*=.7}if(lc&&role==='f')h*=1.8;
    if(role==='v'){if(mode==='cut'){l*=1.3;h*=1.5}else if(mode==='bulk'){l*=.8;h*=.9}if(lc){l*=1.2;h*=1.4}}
    h=Math.min(h,CAP(name,lc?'lc':mode));l=Math.min(l,h);out.push({name,f:BY[name],lo:l,hi:h,role})}
  // a dish needs a real protein part (vegan dishes may get one from a powder or soy)
  return any||out.some(i=>i.role==='p'&&i.hi>0)?out:null}

/* ---------- solve grams (coordinate descent on a quadratic) ----------
   Matches day calories/protein/carbs/fat, each meal's share of calories, each meal's share of protein
   (protein spread through the day), keeps the pre-workout meal low in fat, and pushes fiber up to 15 g per 1000 kcal and keeps saturated fat under about 10 % of calories. */
function solve(meals,T){
  const S={kcal:T.kcal,p:Math.max(T.p,40),c:Math.max(T.c,60),f:Math.max(T.f,25)},Wt={kcal:5,p:4,c:1.4,f:1.6},WM=1.2,WP=1.6,WPW=2,WFIB=2,WSAT=2.5,satT=T.kcal*.09/9,LAM=.015;
  const items=meals.flatMap((m,mi)=>m.items.map(it=>Object.assign(it,{mi,x:(it.lo+it.hi)/2})));
  const pw=meals.map(m=>m.post?(m.kind==='S'?.9:1.1):m.kind==='S'?(m.pw&&m.cardio?.45:.6):m.pw?.8:1),pws=pw.reduce((a,b)=>a+b,0),pT=meals.map((m,i)=>T.p*pw[i]/pws),fibT=T.fib||0;
  const nut=['kcal','p','c','f'],tot={kcal:0,p:0,c:0,f:0,fib:0,sat:0},mk=meals.map(()=>0),mp=meals.map(()=>0),mf=meals.map(()=>0);
  const add=(it,s)=>{nut.forEach(n=>tot[n]+=s*it.x*it.f[n]/100);tot.fib+=s*it.x*it.f.fib/100;tot.sat+=s*it.x*it.f.sat/100;mk[it.mi]+=s*it.x*it.f.kcal/100;mp[it.mi]+=s*it.x*it.f.p/100;mf[it.mi]+=s*it.x*it.f.f/100};
  items.forEach(it=>add(it,1));
  for(let sweep=0;sweep<90;sweep++){for(const it of items){add(it,-1);const m=meals[it.mi];
    let num=0,den=0;for(const n of nut){const a=it.f[n]/100,w=Wt[n]/(S[n]*S[n]);num+=w*a*(T[n]-tot[n]);den+=w*a*a}
    let a=it.f.kcal/100,w=WM/(T.kcal*T.kcal);num+=w*a*(m.share*T.kcal-mk[it.mi]);den+=w*a*a;
    a=it.f.p/100;w=WP/(S.p*S.p);num+=w*a*(pT[it.mi]-mp[it.mi]);den+=w*a*a;
    if(m.pw){a=it.f.f/100;const ft=m.share*T.kcal*.12/9;w=WPW/(S.f*S.f);num+=w*a*(ft-mf[it.mi]);den+=w*a*a}
    if(fibT&&tot.fib<fibT&&it.f.fib){a=it.f.fib/100;w=WFIB/(fibT*fibT);num+=w*a*(fibT-tot.fib);den+=w*a*a}
    if(it.f.sat&&tot.sat+it.x*it.f.sat/100>satT){a=it.f.sat/100;w=WSAT/(satT*satT);num+=w*a*(satT-tot.sat);den+=w*a*a}
    const span=Math.max(20,it.hi-it.lo),pref=it.role==='v'?(it.lo+it.hi)/2:it.lo+(it.hi-it.lo)*.4,wr=LAM/(span*span);num+=wr*pref;den+=wr;
    it.x=Math.max(it.lo,Math.min(it.hi,den?num/den:it.lo));add(it,1)}}
  // round to kitchen-friendly amounts
  for(const it of items){const st=it.name==='Eggs, whole'?50:RANGE_STEP[it.role]||(it.x>150?10:5);it.x=Math.round(it.x/st)*st;if(it.name==='Eggs, whole'&&it.x>0&&it.x<50)it.x=50}
  return items}
function totals(items){return items.reduce((a,it)=>{a.kcal+=it.x*it.f.kcal/100;a.p+=it.x*it.f.p/100;a.c+=it.x*it.f.c/100;a.f+=it.x*it.f.f/100;a.fib+=it.x*it.f.fib/100;a.sat+=it.x*it.f.sat/100;if(PROCD.has(it.name))a.proc+=it.x*it.f.kcal/100;if(isFV(it.f))a.fv+=it.x;a.fs+=it.x*it.f.fs/100;return a},{kcal:0,p:0,c:0,f:0,fib:0,sat:0,proc:0,fv:0,fs:0})}
function quality(meals,o){ // extra checks beyond macros
  let q=0;const pmin=Math.min(25,Math.max(15,.25*(+o.weight||75)));
  meals.forEach(m=>{const p=m.items.reduce((a,it)=>a+it.x*it.f.p/100,0);if(m.kind!=='S'&&p<pmin)q+=.5*(pmin-p)/pmin;
    if(m.post){const pm=(o.ttype==='cardio'?.25:.3)*(+o.weight||75);if(p<pm)q+=.6*(pm-p)/pm}
    // lifters: a protein shake is the go-to after training (if the diet allows one)
    if(m.post&&m.kind==='S'&&o.ttype!=='cardio'&&o.powder!=='no'&&!m.items.some(it=>it.f.cat==='Supplements'&&it.x>=15))q+=(o.fav||[]).includes('shake')?.3:.12;
    if(m.pw){const k=m.items.reduce((a,it)=>a+it.x*it.f.kcal/100,0),f=m.items.reduce((a,it)=>a+it.x*it.f.f/100,0);if(k&&f*9/k>.25)q+=.4*(f*9/k-.25)}});
  // at least 3 meals (2 when eating twice a day) with a full protein portion, about 0.4 g/kg (Aragon & Schoenfeld: 0.4-0.6), when the day's protein allows it
  const need=Math.min(3,meals.length),full=meals.filter(m=>m.items.reduce((a,it)=>a+it.x*it.f.p/100,0)>=Math.min(40,.4*(+o.weight||75),.27*(o.dayP||999))).length;if(full<need)q+=.2*(need-full);
  // 400 g of fruit and vegetables a day (WHO)
  const fv=meals.reduce((a,m)=>a+m.items.reduce((b,it)=>b+(isFV(it.f)?it.x:0),0),0);if(fv<400)q+=.5*(400-fv)/400;
  const fruit=meals.reduce((a,m)=>a+m.items.filter(it=>FRUIT.has(it.name)&&it.x>=60).length,0);if(!fruit)q+=.35;
  // personal taste: liked foods in the day, breakfast the way the person usually eats it
  if(LIKE.size){const lk=new Set(meals.flatMap(m=>m.items.filter(it=>LIKE.has(it.name)&&it.x>=20).map(it=>it.name))).size;q-=Math.min(.45,.15*lk)}
  if(BSTYLE.length)meals.forEach(m=>{if(m.kind==='B'&&m.style&&!BSTYLE.includes(m.style))q+=.3});
  return q}
function score(t,T){const e=(a,b,s)=>Math.abs(a-b)/s;
  return 3*e(t.kcal,T.kcal,T.kcal)+4.5*Math.max(0,(T.p-t.p))/Math.max(T.p,40)+1.2*Math.max(0,(t.p-T.p*1.05))/Math.max(T.p,40)+e(t.c,T.c,Math.max(T.c,60))+e(t.f,T.f,Math.max(T.f,25))+(T.fib?2*Math.max(0,T.fib-t.fib)/T.fib:0)+foodQ(t)}
/* saturated fat under 10 % of calories, processed food under 10 %, free sugar under 5 % */
function foodQ(t){const k=Math.max(t.kcal,1);return 12*Math.max(0,t.sat*9/k-.095)+1.5*Math.max(0,t.proc/k-.1)+10*Math.max(0,t.fs*4/k-.04)}

/* fiber goal: 15 g per 1000 kcal (Norton) and about 30 g a day (Yeo), but no more than 19 g per 1000 kcal on small days */
const fibGoal=k=>Math.round(Math.min(50,Math.max(15*k/1000,Math.min(30,19*k/1000))));
/* ---------- pick dishes ---------- */
const favWeight=(tpl,fav)=>{if(!fav||!fav.length)return 1;let w=1;const names=new Set(fav.flatMap(k=>(FAV[k]||[]).slice(1)));
  tpl.forEach(([alts,lo],i)=>{if(alts.some(a=>names.has(a)))w+=lo>0?3:1});return w};
const ANIMAL=t=>t.some(([alts,lo])=>lo>0&&['meat','fish'].some(g=>TAGS[alts[0]]&&TAGS[alts[0]].has(g)));
const PROT=t=>t.some(([alts,lo,hi,role])=>role==='p'&&(lo>=50||(lo>=20&&alts.some(a=>(BY[a]||{}).cat==='Supplements'))));
const FILLING=t=>t.some(([alts,lo])=>lo>0&&alts.some(a=>/^(Potatoes|Sweet potato|Oats)/.test(a)));
function choose(pool,fav,used,meaty,mode,xw){const c=pool.map((t,i)=>[t,i]).filter(([t,i])=>!used.has(t));const L=c.length?c:pool.map((t,i)=>[t,i]);
  const ws=L.map(([t])=>favWeight(t,fav)*(meaty&&ANIMAL(t)?4:1)*(mode==='cut'&&FILLING(t)?1.8:1)*(PROT(t)?1.8:1)*(xw?xw(t):1)*(LIKE.size&&t.some(([alts])=>alts.some(a=>LIKE.has(a)))?2.5:1)),tot=ws.reduce((a,b)=>a+b,0);let r=Math.random()*tot;for(let i=0;i<L.length;i++){r-=ws[i];if(r<=0)return L[i][0]}return L[L.length-1][0]}

// pasta, noodle, wrap, couscous and bean dishes don't suit low-carb
const LC_SKIP=new Set(M.concat(VM).filter(t=>t.some(([alts,lo,hi,role])=>(role==='c'&&lo>0&&alts.some(a=>/Pasta|pasta|noodles|Tortilla|Couscous|Bulgur/.test(a)))||(role==='p'&&lo>0&&alts.some(a=>/Lentils|Chickpeas|beans/.test(a))))));
function buildDay(T,o,bl){const n=Math.max(1,Math.min(8,Math.round(+o.meals||4))),tr=!!o.train,K=kinds(n,tr),SH=shares(n,tr),nm=names(n,tr)||Array.from({length:n},(_,i)=>i?'Meal '+(i+1):'Breakfast'),used=new Set(),lc=!!o.lc,dayUsed=new Map(),mode=o.mode,cardio=o.ttype==='cardio';
  const ok=pool=>{const L=pool.filter(t=>!(lc&&LC_SKIP.has(t))&&realise(t,bl,lc,1,false));return L.length?L:pool.filter(t=>realise(t,bl,lc,1,false))};
  const D=poolsOf(o),POOL={B:ok(D.B),M:ok(D.M),S:ok(D.S),P:lc?[]:ok(cardio?D.PWC:D.PW),Q:lc?[]:ok(cardio?D.QC:D.QG),E:ok(D.E)};if(!POOL.B.length)POOL.B=POOL.S.length?POOL.S:POOL.M;if(!POOL.S.length)POOL.S=POOL.B;
  if(!POOL.M.length)return null; // every main dish is ruled out by what the person does not eat
  // the meal before training ("Pre-workout", or lunch on a 3-meal day) and the one after it
  let pwi=tr&&!lc?(n>=4?nm.indexOf('Pre-workout'):n===3?1:-1):-1,poi=tr?(nm.indexOf('Post-workout')>=0?nm.indexOf('Post-workout'):pwi>=0&&pwi+1<n?pwi+1:-1):-1;
  const mark=items=>items.forEach(i=>dayUsed.set(i.name,(dayUsed.get(i.name)||0)+1));
  // gym post-workout: a protein shake about half the time (more if the person likes shakes)
  const shakeW=t=>SHAKE(t)?((o.fav||[]).includes('shake')?2.5:1.4):1;
  const bW=t=>t.style?(BSTYLE.includes(t.style)?8:.15):1;
  const meals=[];for(let i=0;i<n;i++){const k=K[i],isPw=i===pwi,isPo=i===poi,isEv=nm[i]==='Evening snack',
      pool=isPw&&k==='S'&&POOL.P.length?POOL.P:isPo&&k==='S'&&POOL.Q.length?POOL.Q:isEv&&POOL.E.length?POOL.E:POOL[k],ref=k==='S'?300:600,scale=Math.max(.4,Math.min(2.6,SH[i]*T.kcal/ref));
    let items=null,style=null;for(let tries=0;tries<10&&!items;tries++){const t=choose(pool,o.fav,used,o.meaty&&!isPo&&!isPw,mode,isPo&&!cardio?shakeW:k==='B'&&BSTYLE.length?bW:null);items=realise(t,bl,lc,scale,false,dayUsed,mode);if(items&&tries<7&&items.some(x=>x.role==='p'&&x.lo>0&&dayUsed.get(x.name)))items=null;if(items){used.add(t);style=t.style}}
    if(!items)for(const t of pool){if(used.has(t))continue;items=realise(t,bl,lc,scale,false,dayUsed,mode);if(items){used.add(t);break}}
    if(!items)for(const t of pool){items=realise(t,bl,lc,scale,false,new Map(),mode);if(items)break}
    items=items||[];mark(items);
    // low-carb: one extra fat source per meal (avocado/olives/cheese with mains, nuts otherwise)
    if(lc&&!items.some(x=>x.role==='f')){let ft=realise([LC_FAT[k==='M'?'M':'B']],bl,false,scale,true,dayUsed,mode);if(!ft||!ft.length)ft=realise([[['Avocado','Cheddar cheese'],0,90,'f']],bl,false,scale,true,dayUsed,mode); /* no nuts */
      if(ft&&ft.length){items=items.concat(ft);mark(ft)}}
    meals.push({name:nm[i]||('Meal '+(i+1)),share:SH[i],items,kind:k,pw:isPw,post:isPo,cardio,style})}
  return meals}

/* generate() and swapMeal() return null instead of a plan for two different reasons: IB_PLAN.why = 'age' (see the age rule) or 'food' (no dish is left) */
const whyNot=w=>{window.IB_PLAN.why=w;return null};
function generate(T,o){o=o||{};if(!genOk(o))return whyNot('age');window.IB_PLAN.why='';const bl=prefBlocked(o);setPrefs(o);let best=null;PLO=Math.max(.6,Math.min(1,(T.p||100)/(T.kcal*.22/4)));
  T=Object.assign({},T);if(T.fib==null)T.fib=fibGoal(T.kcal);
  const MINU={p:40,c:20,v:40,f:10};o.meaty=!o.diet||!o.diet.some(d=>['veg','vgn','pes'].includes(d));
  for(let a=0;a<(o.tries||(isVgn(o)&&o.powder==='no'?64:32));a++){const meals=buildDay(T,o,bl);if(!meals)return whyNot('food');let items=solve(meals,T);
    if(items.some(it=>it.lo===0&&it.x<MINU[it.role])){meals.forEach(m=>{m.items=m.items.filter(it=>!(it.lo===0&&it.x<MINU[it.role]))});items=solve(meals,T)}
    const t=totals(items),s=score(t,T)+quality(meals,Object.assign({dayP:T.p},o));if(!best||s<best.s)best={s,meals,t}}
  const meals=best.meals.map(m=>({name:m.name,items:m.items.filter(it=>it.x>=5).map(it=>({name:it.name,g:it.x}))})).filter(m=>m.items.length);
  return {meals,totals:best.t,score:best.s,fiberTarget:T.fib}}

/* ---------- swap one meal: new dish, same calories and macros ---------- */
function kindOf(name){return name==='Breakfast'?'B':name==='Pre-workout'?'P':name==='Post-workout'?'Q':name==='Evening snack'?'E':/^Snack/.test(name)?'S':'M'}
function swapMeal(T,mealName,o,avoid){o=o||{};if(!genOk(o))return whyNot('age');window.IB_PLAN.why='';PLO=1;setPrefs(o);const bl=prefBlocked(o),lc=(o.diet||[]).includes('lc'),k=kindOf(mealName),avoidS=new Set(avoid||[]);
  const cardio=o.ttype==='cardio',D=poolsOf(o),pools={B:D.B,M:D.M,S:D.S,P:cardio?D.PWC:D.PW,Q:cardio?D.QC:D.QG,E:D.E},base=(pools[k]||D.M).filter(t=>realise(t,bl,lc,1,false)),pool=base.length?base:D.M.filter(t=>realise(t,bl,lc,1,false));if(!pool.length)return whyNot('food');
  const ref=k==='M'||k==='B'?600:300,scale=Math.max(.4,Math.min(2.6,T.kcal/ref));let best=null;
  const t=Object.assign({fib:Math.round((+o.dayKcal?fibGoal(+o.dayKcal)/o.dayKcal:.015)*T.kcal)},T);
  for(let a=0;a<24;a++){const tpl=pool[Math.floor(Math.random()*pool.length)],items=realise(tpl,bl,lc,scale,false,new Map(),o.mode);if(!items)continue;
    const same=items.filter(x=>x.role==='p'&&x.lo>0&&avoidS.has(x.name)).length;if(same&&a<18)continue;
    const meal={name:mealName,share:1,items,kind:k==='M'||k==='B'?k:'S',pw:k==='P',post:k==='Q',cardio};let it=solve([meal],t);
    const MINU={p:40,c:20,v:40,f:10};if(it.some(x=>x.lo===0&&x.x<MINU[x.role])){meal.items=meal.items.filter(x=>!(x.lo===0&&x.x<MINU[x.role]));it=solve([meal],t)}
    const tt=totals(it),sc=score(tt,t)+(it.filter(x=>avoidS.has(x.name)).length*.08);if(!best||sc<best.sc)best={sc,items:it.filter(x=>x.x>=5).map(x=>({name:x.name,g:x.x}))}}
  return best&&best.items.length?best.items:whyNot('food')}

/* ---------- daily targets ----------
   1. Maintenance (TDEE): your real maintenance measured from food logs + weigh-ins if available,
      otherwise upkeep(): Mifflin–St Jeor BMR (or Katch–McArdle when body fat % is known) × daily movement + usual sport (p.am 2),
      or BMR × the old activity level (profiles without p.am).
   2. Goal sets the change by RATE: fat loss 0.25–0.5 % of body weight a week, never more (7,700 kcal per kg; p.rate = chosen speed),
      recomp a small deficit, lean gain +100–450 kcal (Helms: 100–300 for most lifters; p.rate 0.2–0.35 % moves between the two).
      Deficit never more than 25 % of maintenance, never below BMR or 1200/1500 kcal.
   3. Protein (owner's decision, v91): 1.8 g/kg for everyone; losing weight 2.0 (a little fat, toned) or 2.2 (lose fat);
      vegans +10 %, never over 2.4. BMI > 27: at most 1 g per cm of height. A typed g/kg (p.pk) counts up to 2.4.
      No share-of-calories limit and no body-fat formula.
   4. Fat 25 % of calories, at least 0.6 g/kg, at most 35 %. When carbs would fall short, fat drops to
      20 % (min 0.5 g/kg) to make room: lifters 3 g/kg carbs, cardio 5 (ACSM/AND 2016: 5–7 g/kg for ~1 h a day), both 4.
   5. Carbs fill the rest (low-carb: 20 % of calories). No room: carbs go down to 0 first, then fat to its minimum.
   6. Training and rest days are the same: targets.train and targets.rest are equal. Steps never add calories. */
/* ONE age rule for the whole app (accounts from 16, everything that is generated from 18).
   none = empty, 0 or not an age (over 100) · low = under 16 · teen = 16–17: only the person's own log · ok = 18–100.
   u18 = the person was under 18 here: it stays until they answer the health questions and confirm (see A.onbsave) */
const ageState=a=>{const s=String(a==null?'':a).trim(),n=Number(s);return !s||!Number.isFinite(n)||n<=0||n>100?'none':n<16?'low':n<18?'teen':'ok'},ageOk=a=>ageState(a)==='ok',genOk=p=>!!p&&ageOk(p.age)&&!p.u18;
/* the only table of goal names. lose_s and gain_s = the same goal, slower: one name on every screen */
const GOALS={
 lose:{name:'Lose fat',desc:'Drop body fat at a steady pace (about 0.5% of body weight a week)',kcal:-1,loss:.0075},
 lose_s:{name:'Lose fat',desc:'Slowly lean out while keeping your strength',kcal:-1,loss:.004},
 tone:{name:'Get toned (recomp)',desc:'Lose some fat and build some muscle at the same time',kcal:-1,recomp:true},
 keep:{name:'Stay the same weight',desc:'Keep your weight where it is now',kcal:0},
 gain_s:{name:'Build muscle',desc:'Add muscle slowly with very little fat (lean gains)',kcal:1,gain:[2,100,200]},
 gain:{name:'Build muscle',desc:'Grow faster with a bigger surplus (lean bulk)',kcal:1,gain:[3.75,200,450]},
 strong:{name:'Get stronger',desc:'Lift heavier on the big lifts',kcal:null},
 fit:{name:'Get fitter',desc:'Better stamina, heart and lungs',kcal:null},
 health:{name:'Feel healthier',desc:'More energy, better habits, eat cleaner',kcal:null}};
const wGoals=goals=>(goals||[]).map(g=>GOALS[g]).filter(g=>g&&g.kcal!=null);
function goalAdj(goals){const L=wGoals(goals);if(!L.length)return 0;const v=L.reduce((a,g)=>a+(g.loss?-g.loss*20:g.recomp?-.05:g.gain?g.gain[0]/40:0),0)/L.length;return Math.round(v*100)/100} // rough sign/size, used for food choices
/* rate = p.rate, % of body weight a week. It counts only with one main goal and inside its limits; without it: the old speeds, losing at most 0.5 % */
function goalDelta(goals,w,tdee,rate){const L=wGoals(goals),v=L.length===1?+rate||0:0;if(!L.length)return 0;
  const up=g=>{const a=GOALS.gain_s.gain,b=GOALS.gain.gain,t=v>=.2&&v<=.35?(v-.2)/.15:null,[k,lo,hi]=t==null?g.gain:a.map((x,i)=>x+(b[i]-x)*t);return Math.max(lo,Math.min(hi,k*w))};
  return L.reduce((a,g)=>a+(g.loss?-(v>=.25&&v<=.5?v/100:Math.min(.005,g.loss))*w*7700/7:g.recomp?-Math.min(200,.05*tdee):g.gain?up(g):0),0)/L.length}
/* resting energy (Katch–McArdle when body fat is known, otherwise Mifflin–St Jeor) and the lowest daily calories the app ever sets or takes */
const bmrOf=p=>{const w=+p.weight,bf=+p.bf>3&&+p.bf<60?+p.bf:0;return bf?370+21.6*w*(1-bf/100):10*w+6.25*p.height-5*p.age+(p.sex==='f'?-161:5)};
/* daily movement and usual sport (model 2, p.am = 2): p.act = one of MOVE, without planned sport; p.sport = [{k, n: times a week, min: active minutes, i: 1|2|3, on}].
   SPORT = net kcal per kg and hour (easy, medium, hard). on !== true (only planning to start) is not counted. A level that is not in MOVE was chosen by an
   older version on another phone: then its own rule holds, BMR × level. Logged workouts, today's steps, the place and the equipment are never used here. */
const MOVE=[1.25,1.38,1.52,1.65],SPORT={strength:[2.5,3.5,4.5],walk:[2,3,4],run:[6.5,8.5,10],bike:[3.5,5.5,7.5],swim:[4.5,6.5,8.5],other:[3,5,7]},amOn=p=>!!p&&+p.am===2&&MOVE.includes(+p.act),
  sportKcal=p=>!amOn(p)||!Array.isArray(p.sport)?0:p.sport.reduce((a,x)=>{const c=x&&x.on===true&&SPORT[x.k];return c?a+(c[x.i-1]||0)*Math.min(14,Math.max(0,+x.n||0))*Math.min(300,Math.max(0,+x.min||0))/60:a},0)*p.weight/7,
  upkeep=p=>bmrOf(p)*p.act+sportKcal(p);
/* what is missing for calories and protein. Nothing is guessed: with anything missing there is no target, only the log */
const tMiss=p=>[ageOk(p.age)?'':'age',p.sex==='m'||p.sex==='f'?'':'sex',+p.height>0?'':'height',+p.weight>0?'':'weight',+p.act>0||+p.tdee>800?'':'move'].filter(Boolean);
const kcalFloor=p=>Math.ceil(Math.max(p.sex==='f'?1200:1500,Math.round(bmrOf(p)))/10)*10,PMAX=2.4;
function targets(p){if(!genOk(p)||tMiss(p).length)return null;const w=+p.weight,h=+p.height,goals=p.goals||[],bf=+p.bf>3&&+p.bf<60,
  bmr=bmrOf(p),formula=upkeep(p)||0,measured=+p.tdee>800?+p.tdee:0,tdee=measured||formula,
  gym=(p.train||[]).includes('gym'),cardio=(p.train||[]).includes('cardio'),none=!gym&&!cardio&&p.train,lc=(p.diet||[]).includes('lc');
  let delta=p.goals?goalDelta(goals,w,tdee,p.rate):tdee*(+p.goal||0);
  delta=Math.max(delta,-.25*tdee);
  // the same day, training or not (p.extra from older versions is not used)
  let k=Math.round((tdee+delta)/10)*10;if(p.goals&&k<tdee-5.5*w)k+=10;/* rounding never makes losing faster than 0.5 % */
  k=Math.max(kcalFloor(p),k);const bmi=w/((h/100)*(h/100)),lose=delta<0?(p.goals?goals.includes('lose'):+p.goal<=-.15)?2:1:0;
  const pk=Math.min(PMAX,[1.8,2,2.2][lose]*((p.diet||[]).includes('vgn')?1.1:1)),prot=+p.pk>0?Math.min(PMAX,+p.pk)*w:bmi>27?Math.min(pk*w,h):pk*w;
  const cmin=none?0:(cardio&&!gym?5:cardio?4:3)*w,fmin=Math.max(k*.2/9,.5*w);
  let pr=Math.round(prot),c,f;
  if(lc){c=k*.2/4;f=(k-pr*4-c*4)/9}
  else{f=Math.max(fmin,Math.min(k*.35/9,Math.max(.6*w,k*.25/9)));c=(k-pr*4-f*9)/4;if(c<cmin){f=fmin;c=(k-pr*4-f*9)/4}}
  if(f<fmin||c<0){f=fmin;c=Math.max(0,(k-pr*4-f*9)/4)} // too little room: carbs give way first, fat keeps its minimum
  pr=Math.max(0,Math.min(pr,Math.floor((k-f*9)/4)));f=Math.round(f);c=Math.max(0,Math.round((k-pr*4-f*9)/4));
  const day=()=>({kcal:k,p:pr,c,f});
  return {train:day(),rest:day(),meta:{target:Math.round(tdee+delta),bmr:Math.round(bmr),formula:Math.round(formula),tdee:Math.round(tdee),measured:!!measured,delta:Math.round(delta),bf:!!bf,...(amOn(p)?{sport:Math.round(sportKcal(p))}:{})}}}

/* ---------- "What to eat now?" (v114): up to three meals for the calories and protein that are left. Pure: no screen, no storage ----------
   q: {left:{kcal,p}, later:{kcal,p} = everything still planned today, day: kcal of the day, n: meals a day, min: minutes since midnight, o: the same options as generate(),
       plan:[{id,name,items,bad}] = open meals of today, in order · mine:[{name,items}] = dishes of the person's own plans · have:[food names] · own:[item with g = usual grams] = own foods
       seen:[keys already offered]}      item = {id,name,g,kcal,p,c,f} with values per 100 g
   answer: {why:'' | 'age' | 'over' | 'full' | 'food', L:[{src:'plan'|'mine'|'have'|'app', key, name, id, rep, items, kcal, p}], again: the offers start from the beginning}
   rep = the planned meal it would replace, when nothing else fits beside the plan. The foods that must not be eaten (diet, "what I don't eat", never again) hold for every source. */
const sumOf=L=>L.reduce((a,x)=>{const g=x.g/100;a.kcal+=x.kcal*g;a.p+=x.p*g;a.c+=x.c*g;a.f+=x.f*g;return a},{kcal:0,p:0,c:0,f:0});
const nowKind=m=>m<630?'B':m<930?'M':m<1020?'S':m<1290?'D':'S',NOWN={B:'Breakfast',M:'Lunch',D:'Dinner',S:'Snack'},NOSAUCE=/mayonnaise|Salsa|sauce$/i;
function eatNow(q){const o=q.o||{},out=(why,L,again,tight)=>({why,L:L||[],again:!!again,tight:!!tight});if(!genOk(o))return out('age');
  const left=q.left,lk=Math.round(left.kcal);if(lk<0)return out('over');if(lk<100)return out('full');
  setPrefs(o);PLO=1;const lc=(o.diet||[]).includes('lc'),bl=prefBlocked(o),wide=new Set(bl);wide.vgn=bl.vgn;wide.delete('rare');wide.delete('plant');
  const eatable=L=>L.length>0&&!L.some(x=>!(x.kcal>=0)||(o.dislike||[]).includes(x.name)||BY[x.name]&&!okFood(x.name,wide)),later=q.later||{kcal:0,p:0},day=q.day||2000,strict=(o.diet||[]).some(d=>d!=='all'&&d!=='lc')||(o.avoid||[]).length>0;
  /* the room beside the meals that are still planned; without room a new dish can only take the place of the next planned meal */
  const open=(q.plan||[]).filter(m=>sumOf(m.items).kcal>0),beside=left.kcal-later.kcal,next=beside<150&&open[0]||null,ns=next&&sumOf(next.items),rest=next?left.kcal-Math.max(0,later.kcal-ns.kcal):0,/* less is left than is planned: not everything planned fits any more */tight=!!next&&rest<Math.min(150,ns.kcal*.8),room=next?Math.min(tight?left.kcal:rest,ns.kcal*1.15):beside,roomP=next?Math.max(ns.p,left.p-(later.p-ns.p)):left.p-later.p;
  let kd=nowKind(q.min);if(next)kd={B:'B',S:'S',P:'S',Q:'S',E:'S'}[kindOf(next.name)]||(q.min<930?'M':'D');else if(room<Math.min(320,day*.16))kd='S';
  const kind=kd==='D'?'M':kd,size=Math.min(room,Math.max(100,day*(kind==='S'?.17:Math.min(.4,1.3/Math.max(3,+q.n||4))),kind==='S'?0:Math.min(room,350))),pT=Math.max(size*.05/4,Math.min(size*.45/4,roomP*Math.min(1,size/Math.max(room,1)))),seen=new Set(q.seen||[]);
  const keyOf=L=>L.map(x=>x.id||x.name).sort().join('+'),mainOf=L=>{const b=L.slice().sort((a,c)=>c.p*c.g-a.p*a.g)[0];return /^(Chicken|Turkey|Beef|Pork|Oats|Soy milk|Milk|Whey|Eggs?|Tuna|Salmon|Tofu)\b/.exec(b.name)?.[1].replace(/^Egg$/,'Eggs')||b.name};
  const fit=(k,p,sz)=>Math.abs(k-sz)/sz+.9*Math.max(0,pT-p)/Math.max(pT,20),mk=(src,name,items,x)=>{const s=sumOf(items);return Object.assign({src,name,items,kcal:s.kcal,p:s.p,key:src==='plan'?'plan:'+x.id:keyOf(items),main:mainOf(items),fit:fit(s.kcal,s.p,src==='plan'?Math.max(size,Math.min(s.kcal,left.kcal)):size)},x)};
  const name=next?next.name:NOWN[kd],rep=next?{rep:next.id,repName:next.name}:{},okSize=c=>c.kcal>=Math.max(60,size*.5)&&c.kcal<=Math.min(size*1.15+15,room+15);
  /* 1. what is planned */
  const plan=open.filter(m=>!m.bad&&eatable(m.items)&&sumOf(m.items).kcal<=left.kcal*1.1+30).slice(0,2).map(m=>mk('plan',m.name,m.items,{id:m.id})),here=new Set(open.map(m=>keyOf(m.items)));
  /* 2. the person's own dishes, the same foods in another amount */
  const kn=n=>({B:'B',S:'S',P:'S',Q:'S',E:'S'}[kindOf(n)]||'M'),rnd=(g,x)=>{const st=x.name==='Eggs, whole'?50:g>150?10:5;return Math.max(st,Math.round(g/st)*st)};
  const mine=(q.mine||[]).filter(m=>kn(m.name)===kind&&eatable(m.items)&&!here.has(keyOf(m.items))).map(m=>{const k=Math.max(.6,Math.min(1.5,size/Math.max(1,sumOf(m.items).kcal)));return mk('mine',name,k>.93&&k<1.07&&sumOf(m.items).kcal<=room+15?m.items:m.items.map(x=>({...x,g:Math.min(rnd(x.g*k,x),Math.max(x.g,600))})),rep)}).filter(okSize);
  /* 3. foods the person has: simple dishes made only of them, and own foods in about the usual amount (own foods carry no diet marks, so not with a diet or "what I don't eat") */
  const HV=new Set((q.have||[]).filter(n=>BY[n]&&okFood(n,wide)&&!NOSAUCE.test(n))),D=poolsOf(o),pool=kind==='B'?D.B:kind==='S'?D.S:D.M,clean=tp=>{const r=tp.map(([a,l,h,w])=>[Object.assign(a.filter(n=>!NOSAUCE.test(n)||n==='Tomato pasta sauce'&&l>0),a.first?{first:true}:{}),l,h,w]).filter(x=>x[0].length||x[1]>0);r.style=tp.style;return r};
  const T={kcal:size,p:pT,fib:fibGoal(day)*size/day};T.f=lc?size*.4/9:size*.27/9;T.c=Math.max(0,(size-pT*4-T.f*9)/4);
  const cook=(tp,b)=>{const items=realise(tp,b,lc,Math.max(.4,Math.min(2.6,size/(kind==='S'?300:600))),false,new Map(),o.mode);if(!items)return null;const m={share:1,items,kind};let it=solve([m],T);const MINU={p:40,c:20,v:40,f:10};
    if(it.some(x=>x.lo===0&&x.x<MINU[x.role])){m.items=m.items.filter(x=>!(x.lo===0&&x.x<MINU[x.role]));it=solve([m],T)}
    const L=it.filter(x=>x.x>=5).map(x=>({name:x.name,g:x.x,kcal:x.f.kcal,p:x.f.p,c:x.f.c,f:x.f.f}));return L.length&&eatable(L)?L:null};
  const dishes=(src,P,b,tries)=>P.filter(tp=>!(lc&&LC_SKIP.has(tp))).flatMap(tp=>Array.from({length:tries},()=>{const L=cook(tp,b);return L&&mk(src,name,L,{...rep,st:BSTYLE.length&&kind==='B'&&!BSTYLE.includes(tp.style)?1:0})}).filter(c=>c&&okSize(c)));
  const have=dishes('have',pool.map(tp=>clean(tp).map(([a,l,h,w])=>[Object.assign(a.filter(n=>HV.has(n)),a.first?{first:true}:{}),l,h,w])).filter(tp=>tp.every(x=>x[0].length||!x[1])),wide,2);
  const own=strict?[]:(q.own||[]).filter(x=>x.kcal>=20&&x.kcal<=600&&x.g>0&&!(o.dislike||[]).includes(x.name)).map(x=>mk('have',name,[{...x,g:rnd(Math.max(x.g*.5,Math.min(x.g*1.5,size/x.kcal*100)),x)}],rep)).filter(okSize);
  const app=()=>dishes('app',pool.map(clean),bl,3),alt=()=>dishes('app',(kind==='B'?D.S:D.B).concat(kind==='M'?D.S:[]).map(clean),bl,1);
  /* choose: sources in this order, a different main food each time; the ones already offered only when nothing else is left */
  const tiers=[plan,mine,have.concat(own),null,null],rank=L=>L.slice().sort((a,b)=>(a.st||0)-(b.st||0)||a.fit-b.fit);let again=false;const L=[],has=c=>L.some(x=>x.key===c.key),same=c=>L.some(x=>x.main===c.main);
  const add=(old,dup)=>{for(let i=0;i<5&&L.length<3;i++){if(!tiers[i])tiers[i]=i>3?alt():app();for(const c of rank(tiers[i])){if(L.length>2)break;if(has(c)||!old&&seen.has(c.key)||!dup&&same(c))continue;/* a poor fit waits for the next sources */if(!old&&!dup&&i&&i<3&&c.fit>.6)continue;if(old&&seen.has(c.key))again=true;L.push(c)}}};
  add(0,0);
  /* small rests: one simple food is a snack too */
  if(L.length<3)for(const n of ['Apple','Banana','Orange','Skyr','Greek yogurt 0%','Soy milk, unsweetened','Almonds','Walnuts','Blueberries','Carrot','Rice cakes','Cottage cheese','Eggs, whole']){if(L.length>2)break;const f=BY[n];if(!f||!okFood(n,wide))continue;const g=Math.min(CAP(n,o.mode),n==='Eggs, whole'?100:f.cat==='Fruit'||f.cat==='Vegetables'?200:300,size/f.kcal*100),x=[{name:n,g:n==='Eggs, whole'?Math.floor(g/50)*50:Math.floor(g/5)*5,kcal:f.kcal,p:f.p,c:f.c,f:f.f}];if(x[0].g<15)continue;const c=mk('app',name,x,rep);if(c.kcal>=50&&c.kcal<=room+15&&!has(c)&&!same(c)&&!seen.has(c.key))L.push(c)}
  if(L.length<3)add(1,0);if(L.length<3)add(1,1);L.sort((a,b)=>a.fit-b.fit);return L.length?out('',L,again,tight):out('food')}

window.IB_PLAN={ageState,ageOk,genOk,AVOID,BREAKFAST,generate,fiberOf,SUGAR:Object.fromEntries(FOODS.map(f=>[f.name,f.fs])),SAT:Object.fromEntries(FOODS.map(f=>[f.name,f.sat])),swapMeal,eatNow,targets,tMiss,MOVE,SPORT,amOn,upkeep,kcalFloor,PMAX,GOALS,goalAdj,DIETS,FAV,TAGS,okFood,notEaten,blocked,templates:{B,M,SN},vegan:VEG_POOL,why:''};
})();
