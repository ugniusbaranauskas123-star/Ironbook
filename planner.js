// Ironbook meal-plan generator.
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
const GLUTEN_X=['Oats','Oat bran','Muesli','Granola','Cornflakes','Wheat flour','White bread','Whole wheat bread','Rye bread','Dark rye bread','Toast bread','Bagel','Tortilla wrap','Pita bread','Croissant','Crispbread','Instant oatmeal, flavoured','Chocolate breakfast cereal','Bran flakes','English muffin','Brioche bun','Burger bun','Naan bread','Couscous, dry','Bulgur, dry','Pearl barley, dry','Semolina','Pasta, dry','Pasta, cooked','Whole wheat pasta, dry','Egg noodles, dry','Instant noodles, dry','Seitan','Soy sauce','Gnocchi','Protein pancake mix','Protein bar','Granola bar','Pretzels','Cookies','Donut','Muffin','Pancakes','Waffles','Protein cookie','Beer, lager','Kvass','Fish fingers','Crab sticks','Falafel','Plant-based burger patty'];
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
const okFood=(n,bl)=>!!BY[n]&&![...TAGS[n]].some(t=>bl.has(t));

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
const MILK=['Milk 1.5%','Soy milk, unsweetened','Oat milk','Almond milk, unsweetened'];
const YOG=['Greek yogurt 0%','Skyr','Quark (curd cheese) 0.5%','High-protein yogurt'];
const BERRY=['Blueberries','Mixed berries, frozen','Strawberries','Raspberries'];
const RICE=['White rice, dry','Basmati rice, dry','Jasmine rice, dry','Brown rice, dry'];
const OIL=['Olive oil','Rapeseed oil'];
const B=[ // breakfasts
 [I('Oats',40,110,'c'),I(MILK,150,300,'p'),I(['Whey protein','Vegan protein powder'],0,40,'p'),I(['Banana','Apple'],60,130,'v'),I(['Peanut butter','Almond butter'],0,25,'f')],
 [I('Eggs, whole',100,200,'p'),I('Egg whites',0,200,'p'),I(['Whole wheat bread','Rye bread','Rice cakes'],50,130,'c'),I(['Tomato','Cucumber'],80,150,'v'),I(['Avocado','Butter'],0,60,'f')],
 [I(YOG,170,400,'p'),I(['Muesli','Granola','Oats'],30,90,'c'),I(BERRY,80,160,'v'),I(['Walnuts','Almonds','Chia seeds'],0,25,'f')],
 [I(['Cottage cheese','Quark (curd cheese) 0.5%'],150,300,'p'),I(['Rye bread','Dark rye bread','Whole wheat bread','Rice cakes'],50,130,'c'),I(['Cucumber','Tomato','Bell pepper'],80,150,'v'),I(['Butter','Avocado'],0,25,'f')],
 [I('Eggs, whole',100,200,'p'),I(['Turkey ham, deli','Chicken ham, deli','Salmon, smoked'],0,90,'p'),I(['Whole wheat bread','Toast bread','Rye bread'],50,130,'c'),I(['Spinach','Tomato'],60,120,'v'),I(['Gouda cheese','Mozzarella light'],0,30,'f')],
 [I('Protein pancake mix',50,110,'c'),I(YOG,100,250,'p'),I(BERRY,80,150,'v'),I(['Maple syrup','Honey','Zero-calorie syrup'],0,20,'x')],
 [I('Tofu, firm',150,300,'p'),I(['Whole wheat bread','Rye bread','Rice cakes'],50,130,'c'),I(['Spinach','Tomato','Mushrooms'],80,150,'v'),I(OIL,0,10,'f')],
 [I('Oats',40,110,'c'),I(['Soy milk, unsweetened','Oat milk'],150,300,'p'),I('Vegan protein powder',15,40,'p'),I(BERRY,80,150,'v'),I(['Peanut butter','Chia seeds'],0,25,'f')],
 [I(['Buckwheat, dry','Millet, dry','Quinoa, dry'],40,100,'c'),I(YOG,150,300,'p'),I(['Banana','Apple'],60,130,'v'),I(['Walnuts','Almonds'],0,20,'f')],
 // overnight oats
 [I('Oats',40,100,'c'),I(['Skyr','Greek yogurt 0%','High-protein yogurt'],150,300,'p'),I(BERRY,80,150,'v'),I('Chia seeds',0,15,'f'),I(['Milk 1.5%','Soy milk, unsweetened'],0,150,'p')],
 // breakfast egg wrap
 [I('Tortilla wrap',40,120,'c'),I('Eggs, whole',100,200,'p'),I('Egg whites',0,200,'p'),I(['Spinach','Bell pepper','Tomato'],60,130,'v'),I(['Salsa','Cheddar cheese','Mozzarella light'],0,40,'f')],
 // smoked salmon bagel
 [I(['Bagel','Rye bread','Whole wheat bread'],60,130,'c'),I(['Salmon, smoked'],50,120,'p'),I(['Cottage cheese','Cream cheese'],0,80,'p'),I(['Cucumber','Tomato'],60,120,'v')],
 // kefir/yogurt bowl with fruit
 [I(['Quark (curd cheese) 0.5%','Cottage cheese'],150,300,'p'),I(['Kiwi','Peach','Pear','Mango'],100,200,'v'),I(['Granola','Muesli'],20,60,'c'),I(['Walnuts','Almonds','Chia seeds'],0,20,'f')]];
const M=[ // lunches & dinners
 [I(['Chicken breast, raw','Turkey breast, raw'],120,260,'p'),I(RICE,50,140,'c'),I(['Broccoli','Green beans','Mixed vegetables, frozen'],120,250,'v'),I(OIL,0,15,'f'),I(['Soy sauce','Sweet chili sauce'],0,20,'x')],
 [I(['Beef mince 5%, raw','Turkey mince 7%, raw','Chicken mince, raw'],120,240,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],60,150,'c'),I('Tomato pasta sauce',80,180,'v'),I(['Parmesan','Mozzarella light'],0,20,'f'),I(OIL,0,10,'f')],
 [I(['Salmon, raw','Trout, raw','Mackerel, raw'],120,220,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,500,'c'),I(['Green beans','Asparagus','Broccoli'],120,250,'v'),I(OIL,0,10,'f')],
 [I(['Chicken breast, raw','Turkey breast, raw'],100,230,'p'),I(['Tortilla wrap','Pita bread'],60,150,'c'),I(['Bell pepper','Lettuce','Tomato'],100,200,'v'),I(['Hummus','Light mayonnaise','Garlic sauce'],0,40,'f'),I(['Mozzarella light','Feta'],0,30,'f')],
 [I(['Beef sirloin steak, raw','Beef tenderloin, raw'],120,240,'p'),I(['Sweet potato, raw','Potatoes, raw'],200,500,'c'),I(['Mixed vegetables, frozen','Broccoli','Brussels sprouts'],120,250,'v'),I(OIL,0,15,'f')],
 [I(['Turkey breast, raw','Chicken breast, raw','Shrimp, raw'],120,250,'p'),I(['Rice noodles, dry','Egg noodles, dry'],50,130,'c'),I('Stir-fry vegetable mix',150,300,'v'),I(OIL,0,15,'f'),I('Soy sauce',0,20,'x')],
 [I('Tuna, canned in water',100,200,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],60,140,'c'),I(['Sweetcorn, canned','Green peas, frozen'],50,120,'c'),I(['Cucumber','Tomato'],80,150,'v'),I(['Light mayonnaise','Olive oil'],0,30,'f')],
 [I(['Pork tenderloin, raw','Chicken breast, raw'],120,240,'p'),I(['Buckwheat, dry','Pearl barley, dry','Potatoes, raw'],50,140,'c'),I(['Cucumber','Tomato','Cabbage'],100,200,'v'),I(['Sour cream 20%','Olive oil'],0,30,'f')],
 [I(['Cod, raw','Pollock, raw','Hake, raw','Tilapia, raw'],150,300,'p'),I(RICE,50,140,'c'),I(['Spinach','Broccoli','Green beans'],120,250,'v'),I(['Butter','Olive oil'],0,15,'f')],
 [I('Shrimp, raw',120,260,'p'),I(RICE,50,140,'c'),I(['Stir-fry vegetable mix','Zucchini','Bell pepper'],150,300,'v'),I(OIL,0,15,'f'),I(['Soy sauce','Sweet chili sauce'],0,20,'x')],
 [I(['Chicken breast, raw','Turkey breast, raw'],120,240,'p'),I(['Quinoa, dry','Bulgur, dry','Couscous, dry'],50,130,'c'),I(['Cucumber','Tomato','Bell pepper'],150,250,'v'),I('Feta',0,40,'f'),I('Olive oil',0,15,'f')],
 [I(['Lentils, dry'],60,130,'p'),I(RICE,30,110,'c'),I(['Spinach','Cauliflower','Carrot'],120,250,'v'),I(['Tomato pasta sauce','Tomato'],80,150,'v'),I(['Coconut oil','Olive oil'],0,15,'f')],
 [I(['Tofu, firm','Tempeh'],150,320,'p'),I(RICE,50,140,'c'),I('Stir-fry vegetable mix',150,300,'v'),I(['Rapeseed oil','Olive oil'],0,15,'f'),I('Soy sauce',0,20,'x')],
 [I('Chickpeas, canned, drained',130,300,'p'),I(['Quinoa, dry','Bulgur, dry','Couscous, dry'],40,120,'c'),I(['Bell pepper','Cucumber','Tomato'],150,250,'v'),I(['Feta','Hummus'],0,40,'f'),I('Olive oil',0,15,'f')],
 [I('Tempeh',120,250,'p'),I(['Sweet potato, raw','Potatoes, raw'],200,450,'c'),I(['Broccoli','Kale','Green beans'],120,250,'v'),I(OIL,0,15,'f')],
 [I('Eggs, whole',100,200,'p'),I('Egg whites',0,200,'p'),I(RICE,50,130,'c'),I(['Green peas, frozen','Mixed vegetables, frozen'],100,220,'v'),I(OIL,0,12,'f'),I('Soy sauce',0,20,'x')],
 [I(['Chicken thigh, skinless, raw','Chicken breast, raw'],140,260,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,500,'c'),I(['Carrot','Zucchini','Cauliflower'],120,250,'v'),I(OIL,0,12,'f')],
 [I('Black beans, canned',120,280,'p'),I(['Chicken breast, raw','Tofu, firm'],0,180,'p'),I(RICE,40,120,'c'),I('Sweetcorn, canned',40,100,'c'),I(['Salsa','Tomato'],50,120,'v'),I('Avocado',0,80,'f')],
 [I(['Salmon, raw','Tuna steak, raw'],120,220,'p'),I(RICE,50,130,'c'),I(['Edamame','Cucumber'],60,150,'v'),I('Avocado',0,70,'f'),I('Soy sauce',0,20,'x')],
 [I(['Turkey breast, raw','Chicken breast, raw','Beef sirloin steak, raw'],120,240,'p'),I(['Buckwheat, dry','Brown rice, dry'],50,130,'c'),I(['Mushrooms','Onion','Bell pepper'],120,250,'v'),I(OIL,0,15,'f')],
 // turkey chili
 [I(['Turkey mince 7%, raw','Beef mince 5%, raw'],120,230,'p'),I('Kidney beans, canned',60,160,'c'),I(RICE,30,110,'c'),I('Tomato pasta sauce',80,160,'v'),I(['Bell pepper','Onion'],60,150,'v'),I(['Sour cream 20%','Avocado'],0,40,'f')],
 // chicken curry
 [I(['Chicken breast, raw','Chicken thigh, skinless, raw'],130,250,'p'),I(['Basmati rice, dry','Jasmine rice, dry'],50,130,'c'),I(['Spinach','Cauliflower','Green peas, frozen'],120,230,'v'),I('Tomato pasta sauce',60,140,'v'),I(['Greek yogurt 0%','Natural yogurt 2%'],0,80,'p'),I(['Coconut oil','Rapeseed oil'],0,12,'f')],
 // pesto chicken pasta
 [I(['Chicken breast, raw','Turkey breast, raw'],120,240,'p'),I(['Pasta, dry','Whole wheat pasta, dry'],60,140,'c'),I(['Spinach','Tomato','Zucchini'],120,220,'v'),I('Pesto',10,30,'f'),I(['Parmesan','Mozzarella light'],0,20,'f')],
 // burger bowl
 [I(['Beef mince 5%, raw','Turkey mince 7%, raw'],120,220,'p'),I(['Potatoes, raw','Sweet potato, raw'],200,450,'c'),I(['Lettuce','Tomato','Cucumber'],120,220,'v'),I(['Light mayonnaise','Cheddar cheese'],0,30,'f')],
 // cod, potatoes & cabbage salad
 [I(['Cod, raw','Pollock, raw','Hake, raw'],150,300,'p'),I('Potatoes, raw',200,500,'c'),I(['Cabbage','Carrot','Cucumber'],120,230,'v'),I(['Sour cream 20%','Olive oil'],0,30,'f')],
 // shakshuka
 [I('Eggs, whole',100,200,'p'),I('Egg whites',0,150,'p'),I('Tomato pasta sauce',100,200,'v'),I(['Bell pepper','Onion','Spinach'],80,180,'v'),I(['Whole wheat bread','Pita bread','Rye bread'],50,130,'c'),I('Feta',0,40,'f')],
 // lentil bolognese
 [I('Lentils, dry',50,110,'p'),I(['Whole wheat pasta, dry','Pasta, dry'],50,130,'c'),I('Tomato pasta sauce',100,200,'v'),I(['Carrot','Mushrooms','Onion'],80,160,'v'),I('Olive oil',0,12,'f'),I(['Parmesan','Vegan protein powder'],0,20,'f')],
 // tuna rice bowl
 [I('Tuna, canned in water',100,200,'p'),I(RICE,50,130,'c'),I(['Edamame','Cucumber','Sweetcorn, canned'],80,180,'v'),I(['Avocado','Light mayonnaise'],0,60,'f'),I('Soy sauce',0,15,'x')],
 // herring & potatoes (Baltic classic)
 [I(['Herring, raw','Mackerel, raw','Salmon, raw'],120,220,'p'),I('Potatoes, raw',200,450,'c'),I(['Cucumber','Tomato','Beetroot'],100,200,'v'),I(['Sour cream 20%','Rapeseed oil'],0,30,'f')]];
const SN=[ // snacks
 [I(YOG,150,350,'p'),I(BERRY,80,160,'v'),I(['Honey','Granola'],0,25,'c')],
 [I(['Cottage cheese','Quark (curd cheese) 0.5%'],150,300,'p'),I(['Banana','Apple','Pineapple','Peach'],80,160,'v')],
 [I(['Whey protein','Whey isolate','Vegan protein powder'],20,45,'p'),I(['Milk 1.5%','Soy milk, unsweetened','Oat milk'],0,300,'p'),I('Banana',60,140,'v')],
 [I(['Skyr','Greek yogurt 0%'],150,300,'p'),I(['Granola','Muesli'],20,60,'c')],
 [I(['Rice cakes','Whole wheat bread','Rye bread'],25,80,'c'),I(['Turkey ham, deli','Chicken ham, deli','Cottage cheese'],50,150,'p'),I(['Cucumber','Tomato'],50,120,'v')],
 [I('Protein pudding',150,250,'p'),I(BERRY,50,150,'v')],
 [I('Eggs, whole',50,150,'p'),I(['Rice cakes','Rye bread'],20,70,'c'),I(['Cucumber','Tomato'],50,120,'v')],
 [I('Edamame',100,250,'p'),I(['Apple','Orange','Mandarin'],100,200,'v')],
 [I('Hummus',40,100,'f'),I(['Carrot','Bell pepper','Cucumber'],100,200,'v'),I(['Pita bread','Rice cakes'],25,80,'c'),I('Vegan protein powder',0,30,'p')],
 [I(['Apple','Banana','Orange'],100,200,'v'),I(['Almonds','Walnuts','Cashews','Mixed nuts'],15,40,'f'),I(['Whey protein','Vegan protein powder'],0,35,'p')],
 [I(['Tofu, silken','Tofu, firm'],150,300,'p'),I(BERRY,80,150,'v'),I('Maple syrup',0,15,'x')],
 [I('Tuna, canned in water',60,140,'p'),I('Rice cakes',20,60,'c'),I(['Cucumber','Tomato'],60,120,'v'),I('Light mayonnaise',0,15,'f')],
 [I('Tortilla wrap',30,70,'c'),I(['Turkey ham, deli','Chicken ham, deli'],50,120,'p'),I(['Lettuce','Bell pepper','Cucumber'],40,100,'v'),I(['Cottage cheese','Hummus'],0,60,'p')],
 [I(['Kefir 2.5%','Natural yogurt 2%'],200,400,'p'),I(['Banana','Mixed berries, frozen','Peach'],80,150,'v'),I(['Oats','Muesli'],0,40,'c')]];
// evening snack: slow-digesting protein before sleep (ISSN: 30–40 g casein pre-sleep)
const EV=[
 [I(['Quark (curd cheese) 0.5%','Cottage cheese'],200,350,'p'),I(BERRY,60,130,'v'),I(['Walnuts','Almonds'],0,20,'f')],
 [I('Casein protein',25,45,'p'),I(['Milk 1.5%','Soy milk, unsweetened'],0,250,'p'),I(['Kiwi','Apple','Banana'],0,130,'v')],
 [I(['Skyr','Greek yogurt 0%'],200,350,'p'),I(['Kiwi','Mixed berries, frozen'],60,130,'v'),I(['Peanut butter','Chia seeds'],0,15,'f')],
 [I(['Tofu, silken','Tofu, firm'],180,320,'p'),I(['Vegan protein powder'],0,25,'p'),I(BERRY,60,120,'v')]];

/* ---------- meal structure ---------- */
const SHARES={1:[1],2:[.45,.55],3:[.28,.36,.36],4:[.25,.3,.15,.3],5:[.22,.12,.27,.12,.27],6:[.2,.1,.23,.12,.23,.12]};
const KINDS={1:['M'],2:['M','M'],3:['B','M','M'],4:['B','M','S','M'],5:['B','S','M','S','M'],6:['B','S','M','S','M','S']};
function names(n,train){const T={1:['Main meal'],2:['Meal 1','Meal 2'],3:['Breakfast','Lunch','Dinner'],4:['Breakfast','Lunch',train?'Pre-workout':'Snack','Dinner'],
  5:['Breakfast','Snack','Lunch',train?'Pre-workout':'Snack 2','Dinner'],6:['Breakfast','Snack','Lunch',train?'Pre-workout':'Snack 2','Dinner','Evening snack']};return T[n]}
function shares(n){if(SHARES[n])return SHARES[n];const k=[],s=[];for(let i=0;i<n;i++){k.push(i===0?'B':i%2?'S':'M');}const w=k.map(x=>x==='S'?.6:1),t=w.reduce((a,b)=>a+b,0);return w.map(x=>x/t)}
function kinds(n){if(KINDS[n])return KINDS[n];return Array.from({length:n},(_,i)=>i===0?'B':i%2?'S':'M')}

/* ---------- build a dish from a template ---------- */
const RANGE_STEP={x:5,f:5};
/* fiber, g per 100 g (raw/dry), estimated from USDA-type values; animal foods have none */
const FIB={'Almond butter':10,'Almond milk, unsweetened':.3,'Almonds':12.5,'Apple':2.4,'Asparagus':2.1,'Avocado':6.7,'Banana':2.6,'Basmati rice, dry':1,'Bell pepper':2.1,'Black beans, canned':7,'Blueberries':2.4,'Broccoli':2.6,'Brown rice, dry':3.5,'Brussels sprouts':3.8,'Buckwheat, dry':10,'Bulgur, dry':12.5,'Cabbage':2.5,'Carrot':2.8,'Cashews':3.3,'Cauliflower':2,'Chia seeds':34,'Chickpeas, canned, drained':6.5,'Couscous, dry':5,'Cucumber':.5,'Dark rye bread':7,'Edamame':5,'Egg noodles, dry':3.3,'Granola':7,'Green beans':2.7,'Green peas, frozen':5,'Hummus':6,'Kale':4,'Lentils, dry':10.7,'Lettuce':1.3,'Mandarin':1.8,'Mango':1.6,'Millet, dry':8.5,'Mixed berries, frozen':4,'Mixed nuts':7,'Mixed vegetables, frozen':4,'Muesli':8,'Mushrooms':1,'Oat milk':.8,'Oats':10,'Olives':3.2,'Onion':1.7,'Orange':2.4,'Pasta, dry':3.2,'Peach':1.5,'Peanut butter':6,'Pearl barley, dry':15.6,'Pineapple':1.4,'Pita bread':2.2,'Potatoes, raw':2.2,'Protein pancake mix':4,'Pumpkin seeds':6,'Quinoa, dry':7,'Raspberries':6.5,'Rice cakes':3.5,'Rice noodles, dry':1.6,'Rye bread':6,'Salsa':1.6,'Soy milk, unsweetened':.6,'Soy sauce':.8,'Spinach':2.2,'Stir-fry vegetable mix':2.5,'Strawberries':2,'Sweet chili sauce':.5,'Sweet potato, raw':3,'Sweetcorn, canned':2.4,'Tempeh':5,'Tofu, firm':2,'Tofu, silken':.3,'Tomato':1.2,'Tomato pasta sauce':1.8,'Tortilla wrap':3.5,'Vegan protein powder':5,'Walnuts':6.7,'White rice, dry':1.3,'Jasmine rice, dry':1,'Whole wheat bread':7,'Whole wheat pasta, dry':9,'Zucchini':1,'Toast bread':2.5,'Honey':.2,'Jam':1,'Kiwi':3,'Gouda cheese':0};
FOODS.forEach(f=>f.fib=FIB[f.name]||0);
const fiberOf=(name,g)=>(FIB[name]||0)*g/100;
const FRUIT=new Set(FOODS.filter(f=>f.cat==='Fruit').map(f=>f.name));
// absolute most of one food in one meal, whatever the calories
const CAP=(n,mode)=>{const f=BY[n]||{},c=f.cat,cut=mode==='cut';
  if(/oil|Ghee|Butter$|^Butter/.test(n)&&c==='Oils & fats')return cut?12:mode==='lc'?35:25;if(/butter$/.test(n))return cut?20:40;if(c==='Nuts & seeds')return cut?25:50;
  if(/Mayonnaise|mayonnaise|sauce|Salsa|Hummus/.test(n))return 80;if(/Honey|syrup|Jam/.test(n))return 25;if(c==='Supplements')return /pudding|ready/.test(n)?300:50;
  if(/Parmesan|Feta|Gouda|Cheddar|Mozzarella/.test(n))return cut?35:60;if(n==='Avocado')return cut?80:150;if(/Potatoes|Sweet potato/.test(n))return 600;
  if(/, dry$/.test(n))return 180;if(n==='Eggs, whole')return 250;if(c==='Meat'||c==='Fish')return 350;if(/Tofu|Tempeh/.test(n))return 350;
  if(/bread|wrap|Pita|Rice cakes/.test(n))return 160;return 450};
const LC_FAT=[['Avocado','Almonds','Walnuts','Cheddar cheese','Mixed nuts','Olives','Pumpkin seeds'],0,60,'f'];
/* pre-workout: lean protein + easy carbs + fruit, little fat (Nippard: ~0.5 g/kg protein, 1–1.5 g/kg carbs, a fruit; Israetel: ~1/8 of the day, protein:carbs ≈ 1:3) */
const PW=[
 [I(['Chicken breast, raw','Turkey breast, raw'],70,170,'p'),I(['Jasmine rice, dry','White rice, dry','Basmati rice, dry'],40,120,'c'),I(['Banana','Pineapple','Mango'],80,160,'v'),I('Soy sauce',0,15,'x')],
 [I(['Turkey ham, deli','Chicken ham, deli'],50,130,'p'),I(['Rice cakes','Whole wheat bread','Toast bread'],40,110,'c'),I(['Banana','Apple'],80,160,'v'),I(['Jam','Honey'],0,25,'x')],
 [I(['Whey protein','Whey isolate','Vegan protein powder'],20,40,'p'),I('Oats',40,100,'c'),I(['Banana','Blueberries','Mixed berries, frozen'],80,160,'v'),I(['Milk 1.5%','Soy milk, unsweetened','Oat milk'],0,250,'p')],
 [I(['Skyr','Greek yogurt 0%','Quark (curd cheese) 0.5%'],150,320,'p'),I(['Granola','Muesli','Oats'],30,80,'c'),I(['Banana','Blueberries','Strawberries'],80,160,'v'),I('Honey',0,20,'x')],
 [I(['Tofu, firm'],120,260,'p'),I(['Jasmine rice, dry','White rice, dry'],40,120,'c'),I(['Pineapple','Mango','Banana'],80,160,'v'),I('Soy sauce',0,15,'x')]];
const ONCE=n=>(BY[n]||{}).cat==='Supplements';
const dens=n=>(BY[n]||{kcal:0}).kcal;
function realise(tpl,bl,lc,scale,any,dayUsed,mode){const out=[];dayUsed=dayUsed||new Map();
  for(const [alts,lo,hi,role] of tpl){let ok=alts.filter(n=>okFood(n,bl)&&!(ONCE(n)&&dayUsed.get(n)));
    if(!ok.length){if(lo>0)return null;continue}
    const fresh=ok.filter(n=>!dayUsed.get(n)||role==='x'||role==='f');if(fresh.length)ok=fresh;else if(lo===0)continue;
    // cutting: more filling, less dense choices (potatoes over rice, lean over fatty); bulking: denser choices
    if(lc&&role==='p')mode='bulk';
    let name;if((mode==='cut'||mode==='bulk')&&(role==='c'||role==='p')&&ok.length>1&&Math.random()<.7){const srt=ok.slice().sort((a,b)=>dens(a)-dens(b));name=mode==='cut'?srt[0]:srt[srt.length-1]}
    else name=ok[Math.random()<.65?0:Math.floor(Math.random()*ok.length)];
    const sc=(role==='x'||role==='f')?Math.sqrt(scale):scale;
    let l=lo*Math.min(1,sc),h=hi*Math.max(1,sc);if(lc&&role==='c'){l=0;h*=.7}if(lc&&role==='f')h*=1.8;
    if(role==='v'){if(mode==='cut'){l*=1.3;h*=1.5}else if(mode==='bulk'){l*=.8;h*=.8}}
    h=Math.min(h,CAP(name,lc?'lc':mode));l=Math.min(l,h);out.push({name,f:BY[name],lo:l,hi:h,role})}
  // a dish needs a real protein part (vegan dishes may get one from a powder or soy)
  return any||out.some(i=>i.role==='p'&&i.hi>0)?out:null}

/* ---------- solve grams (coordinate descent on a quadratic) ----------
   Matches day calories/protein/carbs/fat, each meal's share of calories, each meal's share of protein
   (protein spread through the day), keeps the pre-workout meal low in fat, and pushes fiber up to 14 g per 1000 kcal. */
function solve(meals,T){
  const S={kcal:T.kcal,p:Math.max(T.p,40),c:Math.max(T.c,60),f:Math.max(T.f,25)},Wt={kcal:5,p:4,c:1.4,f:1.6},WM=1.2,WP=1.6,WPW=2,WFIB=1.2,LAM=.015;
  const items=meals.flatMap((m,mi)=>m.items.map(it=>Object.assign(it,{mi,x:(it.lo+it.hi)/2})));
  const pw=meals.map(m=>m.kind==='S'?.6:m.pw?.8:1),pws=pw.reduce((a,b)=>a+b,0),pT=meals.map((m,i)=>T.p*pw[i]/pws),fibT=T.fib||0;
  const nut=['kcal','p','c','f'],tot={kcal:0,p:0,c:0,f:0,fib:0},mk=meals.map(()=>0),mp=meals.map(()=>0),mf=meals.map(()=>0);
  const add=(it,s)=>{nut.forEach(n=>tot[n]+=s*it.x*it.f[n]/100);tot.fib+=s*it.x*it.f.fib/100;mk[it.mi]+=s*it.x*it.f.kcal/100;mp[it.mi]+=s*it.x*it.f.p/100;mf[it.mi]+=s*it.x*it.f.f/100};
  items.forEach(it=>add(it,1));
  for(let sweep=0;sweep<90;sweep++){for(const it of items){add(it,-1);const m=meals[it.mi];
    let num=0,den=0;for(const n of nut){const a=it.f[n]/100,w=Wt[n]/(S[n]*S[n]);num+=w*a*(T[n]-tot[n]);den+=w*a*a}
    let a=it.f.kcal/100,w=WM/(T.kcal*T.kcal);num+=w*a*(m.share*T.kcal-mk[it.mi]);den+=w*a*a;
    a=it.f.p/100;w=WP/(S.p*S.p);num+=w*a*(pT[it.mi]-mp[it.mi]);den+=w*a*a;
    if(m.pw){a=it.f.f/100;const ft=m.share*T.kcal*.12/9;w=WPW/(S.f*S.f);num+=w*a*(ft-mf[it.mi]);den+=w*a*a}
    if(fibT&&tot.fib<fibT&&it.f.fib){a=it.f.fib/100;w=WFIB/(fibT*fibT);num+=w*a*(fibT-tot.fib);den+=w*a*a}
    const span=Math.max(20,it.hi-it.lo),pref=it.role==='v'?(it.lo+it.hi)/2:it.lo+(it.hi-it.lo)*.4,wr=LAM/(span*span);num+=wr*pref;den+=wr;
    it.x=Math.max(it.lo,Math.min(it.hi,den?num/den:it.lo));add(it,1)}}
  // round to kitchen-friendly amounts
  for(const it of items){const st=it.name==='Eggs, whole'?50:RANGE_STEP[it.role]||(it.x>150?10:5);it.x=Math.round(it.x/st)*st;if(it.name==='Eggs, whole'&&it.x>0&&it.x<50)it.x=50}
  return items}
function totals(items){return items.reduce((a,it)=>{a.kcal+=it.x*it.f.kcal/100;a.p+=it.x*it.f.p/100;a.c+=it.x*it.f.c/100;a.f+=it.x*it.f.f/100;a.fib+=it.x*it.f.fib/100;return a},{kcal:0,p:0,c:0,f:0,fib:0})}
function quality(meals,o){ // extra checks beyond macros
  let q=0;const pmin=Math.min(25,Math.max(15,.25*(+o.weight||75)));
  meals.forEach(m=>{const p=m.items.reduce((a,it)=>a+it.x*it.f.p/100,0);if(m.kind!=='S'&&p<pmin)q+=.5*(pmin-p)/pmin;
    if(m.pw){const k=m.items.reduce((a,it)=>a+it.x*it.f.kcal/100,0),f=m.items.reduce((a,it)=>a+it.x*it.f.f/100,0);if(k&&f*9/k>.25)q+=.4*(f*9/k-.25)}});
  const fruit=meals.reduce((a,m)=>a+m.items.filter(it=>FRUIT.has(it.name)&&it.x>=60).length,0);if(!fruit)q+=.35;return q}
function score(t,T){const e=(a,b,s)=>Math.abs(a-b)/s;
  return 3*e(t.kcal,T.kcal,T.kcal)+2.5*Math.max(0,(T.p-t.p))/Math.max(T.p,40)+.6*Math.max(0,(t.p-T.p*1.15))/Math.max(T.p,40)+e(t.c,T.c,Math.max(T.c,60))+e(t.f,T.f,Math.max(T.f,25))+(T.fib?.8*Math.max(0,T.fib-t.fib)/T.fib:0)}

/* ---------- pick dishes ---------- */
const favWeight=(tpl,fav)=>{if(!fav||!fav.length)return 1;let w=1;const names=new Set(fav.flatMap(k=>(FAV[k]||[]).slice(1)));
  tpl.forEach(([alts,lo],i)=>{if(alts.some(a=>names.has(a)))w+=lo>0?3:1});return w};
const ANIMAL=t=>t.some(([alts,lo])=>lo>0&&['meat','fish'].some(g=>TAGS[alts[0]]&&TAGS[alts[0]].has(g)));
const PROT=t=>t.some(([alts,lo,hi,role])=>role==='p'&&lo>=50);
const FILLING=t=>t.some(([alts,lo])=>lo>0&&alts.some(a=>/^(Potatoes|Sweet potato|Oats)/.test(a)));
function choose(pool,fav,used,meaty,mode){const c=pool.map((t,i)=>[t,i]).filter(([t,i])=>!used.has(t));const L=c.length?c:pool.map((t,i)=>[t,i]);
  const ws=L.map(([t])=>favWeight(t,fav)*(meaty&&ANIMAL(t)?4:1)*(mode==='cut'&&FILLING(t)?1.8:1)*(PROT(t)?1.8:1)),tot=ws.reduce((a,b)=>a+b,0);let r=Math.random()*tot;for(let i=0;i<L.length;i++){r-=ws[i];if(r<=0)return L[i][0]}return L[L.length-1][0]}

const LC_SKIP=new Set([M[1],M[5],M[6],M[11],M[13],M[15],M[17],M[20],M[22],M[26],M[27]]); // bean / pasta-salad dishes don't suit low-carb
function buildDay(T,o,bl){const n=Math.max(1,Math.min(8,Math.round(+o.meals||4))),K=kinds(n),SH=shares(n),nm=names(n,o.train)||Array.from({length:n},(_,i)=>i?'Meal '+(i+1):'Breakfast'),used=new Set(),lc=!!o.lc,dayUsed=new Map(),mode=o.mode;
  const ok=pool=>{const L=pool.filter(t=>!(lc&&LC_SKIP.has(t))&&realise(t,bl,lc,1,false));return L.length?L:pool.filter(t=>realise(t,bl,lc,1,false))};
  const POOL={B:ok(B),M:ok(M),S:ok(SN),P:lc?[]:ok(PW),E:ok(EV)};if(!POOL.B.length)POOL.B=POOL.S.length?POOL.S:POOL.M;if(!POOL.S.length)POOL.S=POOL.B;
  // which meal comes before training: the "Pre-workout" slot, or lunch on a 3-meal day
  const pwi=o.train&&!lc?(n>=4?nm.indexOf('Pre-workout'):n===3?1:-1):-1;
  const mark=items=>items.forEach(i=>dayUsed.set(i.name,(dayUsed.get(i.name)||0)+1));
  const meals=[];for(let i=0;i<n;i++){const k=K[i],isPw=i===pwi,isEv=nm[i]==='Evening snack'||(k==='S'&&i===n-1&&n>=4),pool=isPw&&k==='S'&&POOL.P.length?POOL.P:isEv&&POOL.E.length?POOL.E:POOL[k],ref=k==='S'?300:600,scale=Math.max(.4,Math.min(2.6,SH[i]*T.kcal/ref));
    let items=null;for(let tries=0;tries<10&&!items;tries++){const t=choose(pool,o.fav,used,o.meaty,mode);items=realise(t,bl,lc,scale,false,dayUsed,mode);if(items&&tries<7&&items.some(x=>x.role==='p'&&x.lo>0&&dayUsed.get(x.name)))items=null;if(items)used.add(t)}
    if(!items)for(const t of pool){items=realise(t,bl,lc,scale,false,new Map(),mode);if(items)break}
    items=items||[];mark(items);
    // a very big meal (few meals, high calories) gets a side or dessert instead of giant portions
    if(k!=='S'&&scale>1.45&&!lc){let side=null;for(let tries=0;tries<8&&!side;tries++){const t=choose(POOL.S,o.fav,used,false,mode);side=realise(t,bl,lc,Math.min(2.2,(scale-1)*1.6),false,dayUsed,mode);if(side&&side.some(s=>items.some(x=>x.name===s.name)))side=null}if(side){items=items.concat(side);mark(side)}}
    if(lc)for(let j=0;j<(k==='S'?1:Math.min(4,1+Math.ceil(scale)));j++){const ft=realise([LC_FAT],bl,false,scale,true,dayUsed,mode);if(ft&&ft.length&&!items.some(x=>x.name===ft[0].name)){items=items.concat(ft);mark(ft)}}
    meals.push({name:nm[i]||('Meal '+(i+1)),share:SH[i],items,kind:k,pw:isPw})}
  return meals}

function generate(T,o){o=o||{};const bl=blocked(o.diet);let best=null;
  T=Object.assign({},T);if(T.fib==null)T.fib=Math.min(50,Math.round(14*T.kcal/1000));
  const MINU={p:40,c:20,v:40,f:10,x:5};o.meaty=!o.diet||!o.diet.some(d=>['veg','vgn','pes'].includes(d));
  for(let a=0;a<(o.tries||22);a++){const meals=buildDay(T,o,bl);let items=solve(meals,T);
    if(items.some(it=>it.lo===0&&it.x<MINU[it.role])){meals.forEach(m=>{m.items=m.items.filter(it=>!(it.lo===0&&it.x<MINU[it.role]))});items=solve(meals,T)}
    const t=totals(items),s=score(t,T)+quality(meals,o);if(!best||s<best.s)best={s,meals,t}}
  const meals=best.meals.map(m=>({name:m.name,items:m.items.filter(it=>it.x>=5).map(it=>({name:it.name,g:it.x}))})).filter(m=>m.items.length);
  return {meals,totals:best.t,score:best.s,fiberTarget:T.fib}}

/* ---------- swap one meal: new dish, same calories and macros ---------- */
function kindOf(name){return name==='Breakfast'?'B':name==='Pre-workout'?'P':name==='Evening snack'?'E':/^Snack/.test(name)?'S':'M'}
function swapMeal(T,mealName,o,avoid){o=o||{};const bl=blocked(o.diet),lc=(o.diet||[]).includes('lc'),k=kindOf(mealName),avoidS=new Set(avoid||[]);
  const pools={B,M,S:SN,P:PW,E:EV},base=(pools[k]||M).filter(t=>realise(t,bl,lc,1,false)),pool=base.length?base:M.filter(t=>realise(t,bl,lc,1,false));
  const ref=k==='M'||k==='B'?600:300,scale=Math.max(.4,Math.min(2.6,T.kcal/ref));let best=null;
  const t=Object.assign({fib:Math.round(14*T.kcal/1000)},T);
  for(let a=0;a<24;a++){const tpl=pool[Math.floor(Math.random()*pool.length)],items=realise(tpl,bl,lc,scale,false,new Map(),o.mode);if(!items)continue;
    const same=items.filter(x=>x.role==='p'&&x.lo>0&&avoidS.has(x.name)).length;if(same&&a<18)continue;
    const meal={name:mealName,share:1,items,kind:k==='M'||k==='B'?k:'S',pw:k==='P'};let it=solve([meal],t);
    const MINU={p:40,c:20,v:40,f:10,x:5};if(it.some(x=>x.lo===0&&x.x<MINU[x.role])){meal.items=meal.items.filter(x=>!(x.lo===0&&x.x<MINU[x.role]));it=solve([meal],t)}
    const tt=totals(it),sc=score(tt,t)+(it.filter(x=>avoidS.has(x.name)).length*.08);if(!best||sc<best.sc)best={sc,items:it.filter(x=>x.x>=5).map(x=>({name:x.name,g:x.x}))}}
  return best?best.items:null}

/* ---------- daily targets ----------
   Mifflin–St Jeor BMR × activity. Goal sets the calorie change (fat loss ≈0.5–1 % of body weight a week,
   lean gain ≈0.5–1 % a month). Protein 1.6–2.2 g/kg, capped at 1 g per cm of height for heavier people.
   Fat ≈27 % of calories (at least 0.6 g/kg). Carbs fill the rest. */
const GOALS={
 lose:{name:'Lose fat',desc:'Drop body fat at a steady pace (about 0.5–1% of body weight a week)',kcal:-.2,w:1},
 lose_s:{name:'Lose a little fat',desc:'Slowly lean out while keeping your strength',kcal:-.1,w:1},
 tone:{name:'Get toned (recomp)',desc:'Lose some fat and build some muscle at the same time',kcal:-.05,w:1},
 keep:{name:'Stay the same weight',desc:'Keep your weight where it is now',kcal:0,w:1},
 gain_s:{name:'Gain a little',desc:'Add muscle slowly with very little fat (lean gains)',kcal:.06,w:1},
 gain:{name:'Build muscle',desc:'Grow faster with a bigger surplus (lean bulk)',kcal:.12,w:1},
 strong:{name:'Get stronger',desc:'Lift heavier on the big lifts',kcal:null},
 fit:{name:'Get fitter',desc:'Better stamina, heart and lungs',kcal:null},
 health:{name:'Feel healthier',desc:'More energy, better habits, eat cleaner',kcal:null}};
function goalAdj(goals){const L=(goals||[]).map(g=>GOALS[g]).filter(g=>g&&g.kcal!=null);return L.length?L.reduce((a,g)=>a+g.kcal,0)/L.length:0}
function targets(p){const w=+p.weight||75,h=+p.height||175,a=+p.age||30,goals=p.goals||[],adj=p.goals?goalAdj(goals):(+p.goal||0),
  bmr=10*w+6.25*h-5*a+(p.sex==='f'?-161:5),tdee=bmr*(+p.act||1.465),floor=p.sex==='f'?1200:1500,
  gym=(p.train||[]).includes('gym'),cardio=(p.train||[]).includes('cardio'),none=!gym&&!cardio&&p.train,
  lc=(p.diet||[]).includes('lc'),cut=adj<0,pk=+p.pk||(none?1.5:cut?2.1:1.8),
  rest=Math.max(floor,Math.round(tdee*(1+adj)/10)*10),extra=p.extra!=null&&p.extra!==''?+p.extra:(gym?250:cardio?200:0),
  train=none?rest:rest+Math.round(extra/10)*10;
  const mk=k=>{const pr=Math.round(Math.min(pk*w,Math.max(h,1.6*w*.85),k*.35/4)),c0=lc?Math.round(k*.2/4):null;
    let f=lc?Math.round((k-pr*4-c0*4)/9):Math.round(Math.max(.6*w,k*.27/9));const c=lc?c0:Math.max(0,Math.round((k-pr*4-f*9)/4));return {kcal:k,p:pr,c,f}};
  return {train:mk(train),rest:mk(rest)}}

window.IB_PLAN={generate,fiberOf,swapMeal,targets,GOALS,goalAdj,DIETS,FAV,TAGS,okFood,blocked,templates:{B,M,SN}};
})();
