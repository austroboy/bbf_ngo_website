"""New BBF Connect content: programs, proposed projects, giving options, extra Q&A (English + Bangla).

Honesty rules used here:
- Proposed projects are clearly labelled "Proposed — seeking funding"; budgets are marked indicative.
- No invented numbers, voices, quotes or financial figures. Those are added by BBF staff from real records.
"""

HERO = dict(
    hero_title="Together, a brighter life for every community.",
    hero_title_bn="সবাই মিলে, প্রতিটি জনপদের জন্য আলোকিত জীবন।",
    tagline="Trust. Transparency. Transformation.",
    tagline_bn="আস্থা। স্বচ্ছতা। পরিবর্তন।",
)

# key, title, title_bn, icon, color, status, summary, summary_bn, who, who_bn, body, body_bn, legacy theme
PROGRAMS = [
    ("women", "Women's rights & empowerment", "নারীর অধিকার ও ক্ষমতায়ন", "women", "coral", "active",
     "Access to justice, freedom from violence and a stronger economic position for women and adolescent girls in slums and fisher communities.",
     "বস্তি ও জেলে জনগোষ্ঠীর নারী ও কিশোরীদের ন্যায়বিচারে প্রবেশাধিকার, সহিংসতামুক্ত জীবন ও শক্ত অর্থনৈতিক অবস্থান।",
     "Women and adolescent girls", "নারী ও কিশোরী",
     "<p>Women in Chattogram's slums and coastal fisher communities often cannot reach justice, health care or fair income. BBF organises women into groups, links them with legal aid and mediation, and supports income-generating work through training and small finance.</p><h3>How we work</h3><ul><li>Women's groups and community mediation</li><li>Legal awareness and referral to legal aid</li><li>Skills training and support for small businesses</li><li>Campaigns against early marriage and gender-based violence</li></ul>",
     "<p>চট্টগ্রামের বস্তি ও উপকূলীয় জেলে জনগোষ্ঠীর নারীরা প্রায়ই ন্যায়বিচার, স্বাস্থ্যসেবা বা ন্যায্য আয়ে পৌঁছাতে পারেন না। বিবিএফ নারীদের দলে সংগঠিত করে, আইনি সহায়তা ও সালিশের সাথে যুক্ত করে এবং প্রশিক্ষণ ও ক্ষুদ্র অর্থায়নের মাধ্যমে আয়বর্ধক কাজে সহায়তা করে।</p><h3>আমরা যেভাবে কাজ করি</h3><ul><li>নারী দল ও কমিউনিটি সালিশ</li><li>আইনি সচেতনতা ও আইনি সহায়তায় রেফারেল</li><li>দক্ষতা প্রশিক্ষণ ও ক্ষুদ্র ব্যবসায় সহায়তা</li><li>বাল্যবিবাহ ও জেন্ডারভিত্তিক সহিংসতার বিরুদ্ধে প্রচারণা</li></ul>",
     "women"),
    ("children", "Child rights & education", "শিশু অধিকার ও শিক্ষা", "child", "sun", "active",
     "Moving children out of hazardous work, giving out-of-school children a second chance at learning, and strengthening child protection.",
     "ঝুঁকিপূর্ণ কাজ থেকে শিশুদের ফিরিয়ে আনা, স্কুলবহির্ভূত শিশুদের পড়াশোনার দ্বিতীয় সুযোগ এবং শিশু সুরক্ষা জোরদার করা।",
     "Working, out-of-school and at-risk children", "কর্মজীবী, স্কুলবহির্ভূত ও ঝুঁকিতে থাকা শিশু",
     "<p>Since 2004 child rights has been at the heart of BBF's work — from child advocacy forums and school quality programs to support for children in contact with the law.</p><h3>How we work</h3><ul><li>Non-formal learning centres for out-of-school children</li><li>Withdrawing children from hazardous work, with support to parents</li><li>Child protection committees and child-led forums</li><li>Child-friendly classrooms with schools and communities</li></ul>",
     "<p>২০০৪ সাল থেকে শিশু অধিকার বিবিএফ-এর কাজের কেন্দ্রে — শিশু অ্যাডভোকেসি ফোরাম ও বিদ্যালয় মানোন্নয়ন থেকে শুরু করে আইনের সংস্পর্শে আসা শিশুদের সহায়তা পর্যন্ত।</p><h3>আমরা যেভাবে কাজ করি</h3><ul><li>স্কুলবহির্ভূত শিশুদের জন্য উপানুষ্ঠানিক শিখন কেন্দ্র</li><li>অভিভাবকদের সহায়তাসহ ঝুঁকিপূর্ণ কাজ থেকে শিশুদের ফিরিয়ে আনা</li><li>শিশু সুরক্ষা কমিটি ও শিশুদের নেতৃত্বে ফোরাম</li><li>বিদ্যালয় ও জনগোষ্ঠীর সাথে শিশুবান্ধব শ্রেণিকক্ষ</li></ul>",
     "children"),
    ("disability", "Disability inclusion", "প্রতিবন্ধিতা অন্তর্ভুক্তি", "access", "sky", "active",
     "Self-help groups, skills, small-business support and access to entitlements so persons with disabilities can live with dignity.",
     "স্বনির্ভর দল, দক্ষতা, ক্ষুদ্র ব্যবসায় সহায়তা ও প্রাপ্য সুবিধায় প্রবেশাধিকার — যাতে প্রতিবন্ধী ব্যক্তিরা মর্যাদার সাথে বাঁচতে পারেন।",
     "Persons with disabilities and their families", "প্রতিবন্ধী ব্যক্তি ও তাদের পরিবার",
     "<p>With REHASWISS, Switzerland, BBF has worked with persons with disabilities in Chattogram for two decades — through rehabilitation, the SEED project and now DIPASI.</p><h3>How we work</h3><ul><li>Self-help groups and a united platform for rights</li><li>Market-based skills training and financial support</li><li>Assistive devices, information and referral</li><li>Links to government disability allowances and services</li></ul>",
     "<p>সুইজারল্যান্ডের রেহাসুইস-এর সাথে বিবিএফ দুই দশক ধরে চট্টগ্রামের প্রতিবন্ধী ব্যক্তিদের নিয়ে কাজ করছে — পুনর্বাসন, সিড প্রকল্প এবং এখন দীপাসি-র মাধ্যমে।</p><h3>আমরা যেভাবে কাজ করি</h3><ul><li>স্বনির্ভর দল ও অধিকার আদায়ের ঐক্যবদ্ধ প্ল্যাটফর্ম</li><li>বাজারভিত্তিক দক্ষতা প্রশিক্ষণ ও আর্থিক সহায়তা</li><li>সহায়ক উপকরণ, তথ্য ও রেফারেল</li><li>সরকারি প্রতিবন্ধী ভাতা ও সেবার সাথে সংযোগ</li></ul>",
     "disability"),
    ("health", "Health & youth", "স্বাস্থ্য ও তরুণ", "health", "teal", "active",
     "Maternal and child health in slums, and reproductive health and HIV prevention for young people and garment workers.",
     "বস্তিতে মা ও শিশুর স্বাস্থ্য, এবং তরুণ ও পোশাক শ্রমিকদের প্রজনন স্বাস্থ্য ও এইচআইভি প্রতিরোধ।",
     "Pregnant women, young people and workers", "গর্ভবতী নারী, তরুণ ও শ্রমিক",
     "<p>BBF's first program in 2003 was a youth club initiative on reproductive health, gender and HIV/AIDS. Since then we have worked on maternal health in slums and workplace health in garment factories.</p>",
     "<p>২০০৩ সালে বিবিএফ-এর প্রথম কর্মসূচি ছিল প্রজনন স্বাস্থ্য, জেন্ডার ও এইচআইভি/এইডস নিয়ে যুব ক্লাব উদ্যোগ। এরপর আমরা বস্তিতে মাতৃস্বাস্থ্য এবং পোশাক কারখানায় কর্মস্থলের স্বাস্থ্য নিয়ে কাজ করেছি।</p>",
     "health"),
    ("governance", "Good governance & civil society", "সুশাসন ও নাগরিক সমাজ", "vote", "lilac", "active",
     "Stronger civil society organisations, citizen participation and accountable local government, so rights are protected by law.",
     "শক্তিশালী নাগরিক সমাজ সংগঠন, নাগরিকের অংশগ্রহণ ও জবাবদিহিমূলক স্থানীয় সরকার — যাতে আইনের মাধ্যমে অধিকার সুরক্ষিত থাকে।",
     "Civil society groups, journalists, students", "নাগরিক সংগঠন, সাংবাদিক, শিক্ষার্থী",
     "<p>From training rural journalists on election reporting to the EU-funded SUSHIL project and law-student clinics, BBF helps citizens hold institutions to account.</p>",
     "<p>নির্বাচনী প্রতিবেদন নিয়ে গ্রামীণ সাংবাদিকদের প্রশিক্ষণ থেকে শুরু করে ইউরোপীয় ইউনিয়নের অর্থায়নে সুশীল প্রকল্প ও আইন-শিক্ষার্থীদের ক্লিনিক — বিবিএফ নাগরিকদের প্রতিষ্ঠানের জবাবদিহি চাইতে সহায়তা করে।</p>",
     "governance"),
    ("livelihood", "Livelihoods & the urban poor", "জীবিকা ও শহুরে দরিদ্র", "hand", "green", "active",
     "Decent work, savings and services for low-income families in the city's wards and in fisher communities.",
     "শহরের ওয়ার্ড ও জেলে জনগোষ্ঠীর নিম্ন আয়ের পরিবারের জন্য শোভন কাজ, সঞ্চয় ও সেবা।",
     "Low-income urban and fisher families", "শহুরে ও জেলে নিম্ন আয়ের পরিবার",
     "<p>Through ActionAid's Local Rights Program and the fishermen's cooperative credit union, BBF supports families to earn, save and reach public services.</p>",
     "<p>অ্যাকশনএইডের লোকাল রাইটস প্রোগ্রাম ও জেলেদের সমবায় ক্রেডিট ইউনিয়নের মাধ্যমে বিবিএফ পরিবারগুলোকে আয়, সঞ্চয় ও সরকারি সেবায় পৌঁছাতে সহায়তা করে।</p>",
     "livelihood"),
    ("climate", "Climate action & renewable energy", "জলবায়ু পদক্ষেপ ও নবায়নযোগ্য জ্বালানি", "sun", "green", "new",
     "A new focus: helping low-income and coastal families adapt to floods, heat and cyclones, and bringing clean solar energy to community spaces.",
     "নতুন অগ্রাধিকার: নিম্ন আয়ের ও উপকূলীয় পরিবারকে বন্যা, তাপ ও ঘূর্ণিঝড়ের সাথে খাপ খাওয়াতে সহায়তা এবং কমিউনিটি স্থাপনায় পরিষ্কার সৌরশক্তি পৌঁছে দেওয়া।",
     "Coastal and low-income families", "উপকূলীয় ও নিম্ন আয়ের পরিবার",
     "<p>Chattogram is one of Bangladesh's most climate-exposed cities. Tidal flooding, waterlogging, heatwaves and cyclones hit low-income wards and coastal fisher families first — the same communities BBF has served since 2001.</p>"
     "<p>Building on our work with fisherwomen in coastal Chattogram and Cox's Bazar, BBF is developing a climate action program. <strong>This is a new focus: the activities below are planned and seeking partners.</strong></p>"
     "<h3>What we plan to do</h3><ul><li>Solar power for community learning centres and women's group spaces</li><li>Climate-resilient livelihoods for fisher families (alternative income, savings, early warning)</li><li>Heat and flood preparedness with youth volunteers in city wards</li><li>Tree planting and clean-energy awareness with schools</li></ul>"
     "<p>We will publish every project's plan, budget and progress on this website, so donors can see exactly where support goes.</p>",
     "<p>চট্টগ্রাম বাংলাদেশের অন্যতম জলবায়ু-ঝুঁকিপূর্ণ শহর। জোয়ারের পানি, জলাবদ্ধতা, তাপপ্রবাহ ও ঘূর্ণিঝড় প্রথমে আঘাত করে নিম্ন আয়ের ওয়ার্ড ও উপকূলীয় জেলে পরিবারগুলোকে — ঠিক সেই জনগোষ্ঠী, যাদের সাথে বিবিএফ ২০০১ সাল থেকে কাজ করছে।</p>"
     "<p>উপকূলীয় চট্টগ্রাম ও কক্সবাজারের জেলে নারীদের সাথে আমাদের কাজের অভিজ্ঞতা থেকে বিবিএফ একটি জলবায়ু কর্মসূচি গড়ে তুলছে। <strong>এটি নতুন অগ্রাধিকার: নিচের কাজগুলো পরিকল্পিত এবং সহযোগী খোঁজা হচ্ছে।</strong></p>"
     "<h3>আমাদের পরিকল্পনা</h3><ul><li>কমিউনিটি শিখন কেন্দ্র ও নারী দলের স্থাপনায় সৌরবিদ্যুৎ</li><li>জেলে পরিবারের জন্য জলবায়ু-সহনশীল জীবিকা (বিকল্প আয়, সঞ্চয়, আগাম সতর্কতা)</li><li>শহরের ওয়ার্ডে তরুণ স্বেচ্ছাসেবকদের সাথে তাপ ও বন্যা প্রস্তুতি</li><li>বিদ্যালয়ের সাথে বৃক্ষরোপণ ও পরিষ্কার জ্বালানি বিষয়ে সচেতনতা</li></ul>"
     "<p>প্রতিটি প্রকল্পের পরিকল্পনা, বাজেট ও অগ্রগতি আমরা এই ওয়েবসাইটে প্রকাশ করব, যাতে দাতারা সঠিকভাবে দেখতে পান সহায়তা কোথায় যাচ্ছে।</p>",
     ""),
]

# legacy project short name / title keyword → main group
GROUP_BY_THEME = {"women": "women", "children": "children", "disability": "disability", "health": "youth",
                  "governance": "community", "livelihood": "community"}
GROUP_OVERRIDE = {"BBS": "women", "APILUP": "women", "EFCCC": "women"}

PROPOSED = [
    dict(program="climate", slug="solar-learning-centres", short_name="Solar for Learning",
         title="Solar power for community learning centres", title_bn="কমিউনিটি শিখন কেন্দ্রে সৌরবিদ্যুৎ",
         main_group="children", budget=1200000, location="Low-income wards of Chattogram City Corporation",
         location_bn="চট্টগ্রাম সিটি কর্পোরেশনের নিম্ন আয়ের ওয়ার্ড",
         summary="Rooftop solar and batteries for community learning centres, so children can study in light and fans during load-shedding and heatwaves.",
         summary_bn="কমিউনিটি শিখন কেন্দ্রে ছাদে সৌর প্যানেল ও ব্যাটারি — যাতে লোডশেডিং ও তাপপ্রবাহের সময়ও শিশুরা আলো ও পাখার নিচে পড়তে পারে।",
         objectives="Install solar systems in community learning centres\nTrain centre staff and youth volunteers on basic maintenance\nUse the centres for clean-energy lessons with children and parents",
         objectives_bn="কমিউনিটি শিখন কেন্দ্রে সৌর ব্যবস্থা স্থাপন\nকেন্দ্রের কর্মী ও তরুণ স্বেচ্ছাসেবকদের প্রাথমিক রক্ষণাবেক্ষণ প্রশিক্ষণ\nশিশু ও অভিভাবকদের সাথে পরিষ্কার জ্বালানি বিষয়ে শিক্ষা"),
    dict(program="climate", slug="resilient-fisher-families", short_name="Resilient Coast",
         title="Climate-resilient livelihoods for coastal fisher families", title_bn="উপকূলীয় জেলে পরিবারের জলবায়ু-সহনশীল জীবিকা",
         main_group="women", budget=2500000, location="Coastal Chattogram and Cox's Bazar",
         location_bn="উপকূলীয় চট্টগ্রাম ও কক্সবাজার",
         summary="Alternative income, group savings and early-warning links for fisher families — led by the fisherwomen's groups BBF has worked with.",
         summary_bn="জেলে পরিবারের জন্য বিকল্প আয়, দলীয় সঞ্চয় ও আগাম সতর্কবার্তার সংযোগ — বিবিএফ-এর সাথে কাজ করা জেলে নারী দলগুলোর নেতৃত্বে।",
         objectives="Train fisherwomen's groups in climate-resilient income activities\nSet up group savings for the fishing ban and storm seasons\nConnect households with cyclone early-warning and union services",
         objectives_bn="জেলে নারী দলকে জলবায়ু-সহনশীল আয়মূলক কাজে প্রশিক্ষণ\nমাছ ধরা নিষেধাজ্ঞা ও ঝড়ের মৌসুমের জন্য দলীয় সঞ্চয়\nঘূর্ণিঝড় আগাম সতর্কবার্তা ও ইউনিয়ন সেবার সাথে পরিবারগুলোর সংযোগ"),
    dict(program="disability", slug="accessible-chattogram", short_name="Accessible Chattogram",
         title="Accessible Chattogram: assistive devices and inclusive work", title_bn="প্রবেশগম্য চট্টগ্রাম: সহায়ক উপকরণ ও অন্তর্ভুক্তিমূলক কাজ",
         main_group="disability", budget=800000, location="Chattogram City Corporation", location_bn="চট্টগ্রাম সিটি কর্পোরেশন",
         summary="Wheelchairs, hearing aids and other assistive devices, plus job links with local employers, for persons with disabilities.",
         summary_bn="প্রতিবন্ধী ব্যক্তিদের জন্য হুইলচেয়ার, শ্রবণযন্ত্র ও অন্যান্য সহায়ক উপকরণ, এবং স্থানীয় নিয়োগকর্তাদের সাথে কাজের সংযোগ।",
         objectives="Assess needs and provide assistive devices\nPartner with local employers for inclusive jobs\nHelp families claim disability allowances",
         objectives_bn="চাহিদা যাচাই করে সহায়ক উপকরণ প্রদান\nঅন্তর্ভুক্তিমূলক চাকরির জন্য স্থানীয় নিয়োগকর্তাদের সাথে অংশীদারিত্ব\nপরিবারগুলোকে প্রতিবন্ধী ভাতা পেতে সহায়তা"),
    dict(program="children", slug="safe-futures", short_name="Safe Futures",
         title="Safe Futures: back to learning for working children", title_bn="নিরাপদ ভবিষ্যৎ: কর্মজীবী শিশুদের পড়াশোনায় ফেরা",
         main_group="children", budget=1000000, location="Chattogram City Corporation", location_bn="চট্টগ্রাম সিটি কর্পোরেশন",
         summary="Learning support, school materials and family income help so children can leave hazardous work and stay in school.",
         summary_bn="শিখন সহায়তা, শিক্ষা উপকরণ ও পরিবারের আয়ে সহায়তা — যাতে শিশুরা ঝুঁকিপূর্ণ কাজ ছেড়ে স্কুলে থাকতে পারে।",
         objectives="Identify children in hazardous work with communities\nProvide learning support and school materials\nSupport parents with income activities so children can stay in school",
         objectives_bn="জনগোষ্ঠীর সাথে ঝুঁকিপূর্ণ কাজে থাকা শিশুদের চিহ্নিত করা\nশিখন সহায়তা ও শিক্ষা উপকরণ প্রদান\nশিশুরা যাতে স্কুলে থাকতে পারে সেজন্য অভিভাবকদের আয়মূলক কাজে সহায়তা"),
]

# amount, title, title_bn, icon, program key
OPTIONS = [
    (500, "Towards learning materials for an out-of-school child", "স্কুলবহির্ভূত শিশুর শিক্ষা উপকরণে সহায়তা", "book", "children"),
    (1000, "Towards an assistive device for a person with a disability", "প্রতিবন্ধী ব্যক্তির সহায়ক উপকরণে সহায়তা", "access", "disability"),
    (2000, "Towards legal-aid support for a woman facing violence", "সহিংসতার শিকার নারীর আইনি সহায়তায়", "women", "women"),
    (3000, "Towards solar light for a learning centre", "শিখন কেন্দ্রের সৌর আলোয় সহায়তা", "sun", "climate"),
    (5000, "Towards emergency support for a family in crisis", "সংকটে পড়া পরিবারের জরুরি সহায়তায়", "home", ""),
    (10000, "Where it is needed most", "যেখানে সবচেয়ে বেশি প্রয়োজন", "heart", ""),
]

MILESTONES_NEXT = [
    ("2026", "done", "BBF Connect: online giving with donation tracking", "বিবিএফ কানেক্ট: ডোনেশন ট্র্যাকিংসহ অনলাইন অনুদান",
     "A new website where anyone can give securely, track their gift, start a verified fundraiser and see our documents.",
     "নতুন ওয়েবসাইট, যেখানে যে কেউ নিরাপদে অনুদান দিতে, নিজের অনুদান ট্র্যাক করতে, যাচাইকৃত ফান্ডরেইজার শুরু করতে এবং আমাদের নথি দেখতে পারেন।"),
    ("2027", "next", "Climate action program begins", "জলবায়ু কর্মসূচির সূচনা",
     "Starting with solar power for learning centres and climate-resilient livelihoods for fisher families — as funding is secured.",
     "শিখন কেন্দ্রে সৌরবিদ্যুৎ ও জেলে পরিবারের জলবায়ু-সহনশীল জীবিকা দিয়ে শুরু — অর্থায়ন নিশ্চিত হওয়ার সাথে সাথে।"),
    ("2027", "next", "Annual report and audited accounts published online", "বার্ষিক প্রতিবেদন ও নিরীক্ষিত হিসাব অনলাইনে প্রকাশ",
     "Every year's report, audit and financial summary in our Transparency Centre.",
     "প্রতি বছরের প্রতিবেদন, নিরীক্ষা ও আর্থিক সারসংক্ষেপ আমাদের স্বচ্ছতা কেন্দ্রে।"),
    ("2028", "next", "DIPASI completes its five-year cycle", "দীপাসি-র পাঁচ বছর মেয়াদ পূর্ণ",
     "Self-help groups of persons with disabilities running on their own, with lessons shared openly.",
     "প্রতিবন্ধী ব্যক্তিদের স্বনির্ভর দল নিজেরাই পরিচালিত হবে, অভিজ্ঞতা সবার সাথে ভাগ করা হবে।"),
]

AREA_COORDS = {
    "Chattogram City Corporation": (22.3569, 91.7832),
    "East Bakalia": (22.3440, 91.8460),
    "Coastal Chattogram & Cox's Bazar": (21.4272, 92.0058),
    "Patiya Upazila": (22.2950, 91.9790),
    "Peri-urban Chattogram": (22.4300, 91.8300),
    "Chittagong Hill Tracts": (22.6533, 92.1789),
}

FAQS_EXTRA = [
    ("Is it safe to donate online?",
     "Yes. Payments go through SSLCommerz, Bangladesh's licensed payment gateway. BBF never sees or stores your card or bKash PIN. Every successful gift gets a Donation ID and a receipt.",
     "অনলাইনে অনুদান দেওয়া কি নিরাপদ?",
     "হ্যাঁ। পেমেন্ট হয় বাংলাদেশের লাইসেন্সপ্রাপ্ত পেমেন্ট গেটওয়ে এসএসএলকমার্জের মাধ্যমে। বিবিএফ কখনো আপনার কার্ড বা বিকাশ পিন দেখে না বা সংরক্ষণ করে না। প্রতিটি সফল অনুদানে একটি ডোনেশন আইডি ও রসিদ পাবেন।"),
    ("How can I see how my donation was used?",
     "Open 'Track donation' and enter your Donation ID (for example BBF-2612-000123). You will see each stage: received, allocated, in use, reported and completed, with notes from our team.",
     "আমার অনুদান কীভাবে ব্যবহার হলো তা কীভাবে দেখব?",
     "'ডোনেশন ট্র্যাক' খুলে আপনার ডোনেশন আইডি দিন (যেমন BBF-2612-000123)। প্রতিটি ধাপ দেখতে পাবেন: গৃহীত, বরাদ্দ, ব্যবহৃত হচ্ছে, প্রতিবেদিত ও সম্পন্ন — সাথে আমাদের দলের নোট।"),
    ("Can I give without showing my name?",
     "Yes. Tick 'Give anonymously' on the donate page. Your name will not appear anywhere on the website.",
     "নাম প্রকাশ না করে কি অনুদান দেওয়া যায়?",
     "হ্যাঁ। অনুদান পাতায় 'নাম প্রকাশ না করে দিন' টিক দিন। ওয়েবসাইটের কোথাও আপনার নাম দেখাবে না।"),
    ("Who can start a fundraiser?",
     "Anyone — for medical treatment, education, disaster relief, disability support or a community need. BBF checks the documents and calls the organiser before a fundraiser goes live.",
     "কে ফান্ডরেইজার শুরু করতে পারেন?",
     "যে কেউ — চিকিৎসা, শিক্ষা, দুর্যোগ ত্রাণ, প্রতিবন্ধিতা সহায়তা বা কমিউনিটির কোনো প্রয়োজনে। লাইভ হওয়ার আগে বিবিএফ কাগজপত্র যাচাই করে এবং আয়োজকের সাথে ফোনে কথা বলে।"),
    ("How do I make a complaint?",
     "Use the Feedback page. You can stay anonymous. You get a reference number to check our response. Safeguarding and fraud concerns go directly to senior management.",
     "কীভাবে অভিযোগ জানাব?",
     "মতামত পাতা ব্যবহার করুন। নাম গোপন রাখতে পারেন। একটি রেফারেন্স নম্বর পাবেন, যা দিয়ে আমাদের জবাব দেখতে পারবেন। সুরক্ষা ও প্রতারণা সংক্রান্ত অভিযোগ সরাসরি ঊর্ধ্বতন ব্যবস্থাপনার কাছে যায়।"),
    ("Who is ALOK?",
     "ALOK is BBF's AI assistant on this website. It answers questions about BBF using our published information. For anything personal or urgent, please call our office.",
     "আলোক কে?",
     "আলোক হলো এই ওয়েবসাইটে বিবিএফ-এর এআই সহকারী। আমাদের প্রকাশিত তথ্য থেকে বিবিএফ সম্পর্কে প্রশ্নের উত্তর দেয়। ব্যক্তিগত বা জরুরি বিষয়ে অনুগ্রহ করে আমাদের অফিসে ফোন করুন।"),
]

PAGE_MENU = {"involve": "involve", "about": "about", "resources": "trust", "": ""}
SKIP_PAGES = {"transparency"}  # replaced by the built-in Transparency Centre
