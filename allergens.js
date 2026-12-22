/* Allergens of the foods in foods.js: the 14 groups of Regulation (EU) No 1169/2011, Annex II (oats count as gluten there).
   GENERAL DATA, not label data: recipes differ by brand and country, so the person must always read the label.
   h = in it by nature or in the usual recipe · m = often in it or common cross-contact, differs by brand · u = 1: the recipe differs so much that nothing can be promised.
   Used only by the plan generator (planner.js, option o.allergies): h, m, u and foods missing here are all blocked. Nothing on screen may call a plan safe because of it.
   A new food in foods.js needs a row here, otherwise people with an allergy never get it. Test: python3 tools/allergen_test.py */
(function(){
const D={},L=(names,h,m,u)=>names.split('|').forEach(n=>{h=h||'';m=m||'';const H=h.split(' ').filter(Boolean);D[n]={h:H,m:m.split(' ').filter(a=>a&&!H.includes(a)),u:u?1:0}});
// raw meat, plain
L('Chicken breast, raw|Chicken breast, cooked|Chicken thigh, skinless, raw|Chicken thigh, with skin, roasted|Chicken drumstick, roasted|Chicken wings, roasted|Chicken mince, raw|Turkey breast, raw|Turkey mince 7%, raw|Beef mince 5%, raw|Beef mince 10%, raw|Beef mince 20%, raw|Beef sirloin steak, raw|Beef ribeye, raw|Beef tenderloin, raw|Pork tenderloin, raw|Pork chop, raw|Pork neck (collar), raw|Pork belly, raw|Lamb leg, raw|Veal, raw|Duck breast, skinless, raw|Beef liver, raw|Chicken liver, raw|Rabbit, raw|Venison, raw','','');
const DELI='gluten egg soy milk celery mustard sulph';
L('Bacon, raw|Ham, cooked|Smoked sausage|Salami|Pork sausages|Turkey ham, deli|Chicken ham, deli|Roast beef, deli|Chicken sausages|Pepperoni|Corned beef, canned','',DELI);
L('Beef jerky','','soy gluten milk celery mustard sesame sulph fish');
// fish: processing lines are shared with shellfish
L('Salmon, raw|Salmon, smoked|Tuna steak, raw|Cod, raw|Pollock, raw|Hake, raw|Tilapia, raw|Trout, raw|Mackerel, raw|Herring, raw|Salmon, cooked|Cod, cooked','fish','crust mollusc');
L('Tuna, canned in water|Tuna, canned in oil, drained|Sardines, canned in oil','fish','crust mollusc soy');
L('Pickled herring','fish','gluten crust mollusc mustard sulph celery milk egg');
L('Shrimp, raw|Shrimp, cooked','crust','sulph fish mollusc');L('Squid, raw','mollusc','crust fish sulph');L('Mussels, raw','mollusc','crust fish');
L('Crab sticks','fish egg gluten','crust mollusc soy milk sulph',1);L('Fish fingers','fish gluten','crust mollusc milk egg mustard soy celery',1);
L('Eggs, whole|Egg whites|Egg yolk','egg','');
L('Milk 0.5%|Milk 1.5%|Milk 2.5%|Milk 3.5%|Lactose-free milk 1.5%|Kefir 2.5%|Buttermilk|Greek yogurt 0%|Greek yogurt 2%|Greek yogurt 10%|Natural yogurt 2%|Quark (curd cheese) 0.5%|Quark (curd cheese) 5%|Quark (curd cheese) 9%|Cottage cheese|Cottage cheese, low-fat|Mozzarella|Mozzarella light|Feta|Halloumi|Cream cheese|Ricotta|Sour cream 20%|Cream 30%|Brie|String cheese|Butter|Ghee','milk','');
L('Skyr|High-protein yogurt|Fruit yogurt','milk','nuts gluten');
L('Gouda cheese|Cheddar cheese|Parmesan|Emmental cheese','milk','egg');
L('Glazed curd snack bar','milk','soy nuts peanut gluten egg',1);
L('Tofu, firm|Tofu, silken','soy','');L('Tempeh|Edamame|Soy chunks, dry','soy','gluten');L('Seitan','gluten','soy');
L('Lentils, dry|Chickpeas, dry','','gluten mustard soy');L('Lentils, cooked','','gluten mustard soy sulph');
L('Chickpeas, canned, drained|Black beans, canned|Kidney beans, canned|White beans, canned','','sulph');
L('Green peas, frozen','','');L('Hummus','sesame','milk gluten nuts soy mustard sulph');
L('Plant-based burger patty','','soy gluten egg milk celery mustard sesame nuts sulph lupin',1);L('Falafel','','gluten sesame soy egg milk mustard celery sulph',1);
L('Oats|Oat bran','gluten','nuts milk soy');L('Muesli|Granola','gluten nuts','milk soy peanut sesame sulph lupin');L('Cornflakes|Bran flakes','gluten','milk nuts peanut soy');
L('Instant oatmeal, flavoured','gluten','milk nuts peanut soy sesame sulph',1);L('Chocolate breakfast cereal','gluten','milk nuts peanut soy',1);
L('White rice, dry|White rice, cooked|Brown rice, dry|Brown rice, cooked|Basmati rice, dry|Jasmine rice, dry','','');
L('Microwave rice, cooked','','soy milk celery gluten',1);
L('Rice cakes','','gluten sesame milk soy');L('Rice noodles, dry','','gluten');
L('Buckwheat, dry|Buckwheat, cooked|Quinoa, dry|Quinoa, cooked|Millet, dry','','gluten');
L('Couscous, dry|Bulgur, dry|Pearl barley, dry|Semolina|Wheat flour','gluten','soy mustard lupin');
L('Pasta, dry|Pasta, cooked|Whole wheat pasta, dry','gluten','egg soy mustard lupin');L('Egg noodles, dry','gluten egg','soy mustard');
L('Instant noodles, dry','gluten','soy milk egg celery sesame crust fish mollusc mustard',1);
L('White bread|Whole wheat bread|Rye bread|Dark rye bread|Toast bread|Pita bread|Tortilla wrap|Bagel|Crispbread|English muffin|Burger bun','gluten','milk egg soy sesame nuts peanut lupin mustard sulph');
L('Naan bread','gluten milk','egg soy sesame nuts mustard lupin');L('Croissant|Brioche bun','gluten milk egg','soy sesame nuts peanut lupin');
L('Gnocchi','','gluten egg milk sulph soy');L('Oven fries|Hash browns, baked','','gluten sulph milk celery');L('Mashed potatoes','milk','sulph celery');
L('Potatoes, raw|Potatoes, boiled|Sweet potato, raw|Sweet potato, baked|Sweetcorn, canned|Broccoli|Cauliflower|Spinach|Kale|Lettuce|Cucumber|Tomato|Bell pepper|Carrot|Onion|Garlic|Zucchini|Eggplant|Mushrooms|Green beans|Asparagus|Brussels sprouts|Cabbage|Beetroot|Radish|Leek|Pumpkin','','');
L('Celery','celery','');L('Sauerkraut|Olives','','sulph');L('Pickled cucumbers','','mustard celery sulph');
L('Mixed vegetables, frozen','','celery');L('Stir-fry vegetable mix','','celery soy gluten sesame');
L('Banana|Apple|Pear|Orange|Mandarin|Grapefruit|Strawberries|Blueberries|Raspberries|Mixed berries, frozen|Cherries|Watermelon|Melon|Pineapple|Mango|Kiwi|Peach|Plum|Lemon|Avocado','','');
L('Grapes','','sulph');L('Dates, dried|Raisins|Prunes','','sulph nuts peanut sesame');L('Dried apricots','sulph','nuts peanut sesame');L('Coconut flesh','','sulph');
L('Almonds|Walnuts|Cashews|Hazelnuts|Pistachios|Brazil nuts|Macadamia nuts|Pecans','nuts','peanut sesame milk soy gluten');
L('Mixed nuts','nuts','peanut sesame milk soy gluten sulph');L('Peanuts|Peanut butter|Powdered peanut butter','peanut','nuts sesame soy milk gluten');
L('Almond butter','nuts','peanut sesame soy milk gluten');
L('Sunflower seeds|Pumpkin seeds|Chia seeds|Flaxseed','','gluten nuts peanut sesame soy');L('Sesame seeds|Tahini','sesame','nuts peanut gluten');
L('Olive oil|Rapeseed oil|Sunflower oil|Coconut oil','','');L('Margarine','','milk soy');
L('Mayonnaise|Light mayonnaise','egg mustard','milk celery soy gluten sulph');
L('Mustard','mustard','sulph gluten celery');L('Soy sauce','soy gluten','');L('Pesto','milk nuts','egg peanut gluten soy celery sulph',1);
L('Tomato pasta sauce','','celery milk gluten soy egg mustard sulph',1);L('Salsa','','celery sulph mustard gluten',1);
L('Ketchup','','celery mustard sulph',1);L('BBQ sauce','','celery mustard soy gluten fish sulph',1);L('Sweet chili sauce','','fish soy gluten sulph crust mollusc sesame',1);L('Garlic sauce','','milk egg mustard celery soy gluten sulph',1);
L('Balsamic vinegar','sulph','');L('Honey|Maple syrup|Sugar|Cola|Cola zero|Sparkling water|Coffee, black','','');L('Coconut water|Jam|Orange juice|Apple juice','','sulph');
L('Chocolate hazelnut spread','nuts milk','soy peanut gluten');L('Zero-calorie syrup','','milk soy nuts sulph',1);
L('Dark chocolate 70%','','milk soy nuts peanut gluten sesame');L('Milk chocolate','milk','soy nuts peanut gluten sesame egg');
L('Protein bar|Protein cookie','','milk soy nuts peanut gluten egg sesame sulph lupin',1);L('Granola bar','gluten','milk soy nuts peanut sesame sulph egg',1);
L('Popcorn, air-popped','','');L('Microwave popcorn, butter','','milk soy',1);L('Potato chips|Tortilla chips','','milk soy gluten celery mustard sesame',1);
L('Pretzels','gluten','milk soy sesame nuts peanut egg',1);L('Cookies|Donut|Muffin|Pancakes|Waffles','gluten','milk egg soy nuts peanut sesame lupin sulph',1);
L('Ice cream|Frozen yogurt','milk','egg nuts peanut soy gluten sulph',1);L('Gummy candy','','gluten sulph milk soy',1);L('Rice pudding','milk','gluten egg nuts soy',1);
L('Energy drink|Sports drink','','sulph soy',1);L('Kvass','gluten','sulph');L('Beer, lager','gluten','sulph');L('Red wine','sulph','egg milk');
L('Oat milk','gluten','nuts soy');L('Almond milk, unsweetened','nuts','soy gluten');L('Soy milk, unsweetened','soy','nuts gluten');L('Latte','milk','soy nuts');
L('Iced coffee, sweetened','milk','soy nuts gluten',1);L('Fruit smoothie','','milk soy nuts gluten sulph celery',1);L('Chocolate milk, low-fat','milk','soy nuts gluten');
const POW='egg nuts peanut gluten sesame';
L('Whey protein|Whey isolate|Casein protein','milk soy',POW);
L('Vegan protein powder','','soy milk lupin mustard '+POW,1);L('Mass gainer','milk','soy '+POW,1);L('Protein pudding|Protein drink, ready','milk','soy nuts gluten egg peanut',1);L('Protein pancake mix','gluten milk egg','soy nuts peanut sesame lupin',1);
// ready meals: composition unknown by definition; h only where the name fixes it
const RM='gluten egg soy milk celery mustard sesame sulph';const rm=(n,h)=>L(n,h,RM.split(' ').concat('fish crust mollusc nuts peanut lupin'.split(' ')).filter(x=>!h.split(' ').includes(x)).join(' '),1);
rm('Pizza margherita|Pepperoni pizza|Cheeseburger|Lasagna|Mac and cheese|Quark pancakes','gluten milk');rm('Kebab in pita|Burrito|Chicken wrap|Hot dog|Club sandwich|Spaghetti bolognese|Meat dumplings|Meat pastry, baked|Ramen, restaurant|Fried chicken, breaded|Chicken nuggets','gluten');
rm('Sushi maki, salmon|Poke bowl, salmon','fish');rm('Fish and chips','fish gluten');rm('Cold beetroot soup|Greek salad|Chicken tikka masala','milk');rm('Omelette, plain|Potato pancakes','egg');rm('Chicken caesar salad','milk egg');
rm('Fries, fast food|Chicken soup|Borscht|Potato dumplings with meat|Chicken burrito bowl|Pad thai|Fried rice','');
window.FOOD_ALG=D;
window.ALG_CODES='gluten crust egg fish peanut soy milk nuts celery mustard sesame sulph lupin mollusc'.split(' ');
})();
