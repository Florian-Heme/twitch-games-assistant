const pptxgen = require("pptxgenjs");
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
pres.author = "Florian Heme";
pres.title = "Assistant IA — Jeux vidéo & Twitch";

// ── Palette (violet Twitch) ──────────────────────────────────────────────
const PURPLE="9146FF", DARKBG="18181B", DARK="1F1F23", WHITE="FFFFFF",
      CARD="F3F1FA", GREY="6B6B72", LPURPLE="C7B3FF", DPURPLE="6B3FB8";
const HF="Calibri", BF="Calibri";
const W=13.3, H=7.5, M=0.65;

function badge(slide, n, x, y, d=0.55, bg=PURPLE, fg=WHITE){
  slide.addShape(pres.shapes.OVAL,{x,y,w:d,h:d,fill:{color:bg}});
  slide.addText(String(n),{x,y,w:d,h:d,align:"center",valign:"middle",
    fontFace:HF,fontSize:18,bold:true,color:fg,margin:0});
}
function title(slide, t, color=DARK){
  slide.addText(t,{x:M,y:0.45,w:W-2*M,h:0.8,fontFace:HF,fontSize:32,bold:true,
    color,align:"left",valign:"middle",margin:0});
}

// ════ SLIDE 1 — TITRE ════
let s=pres.addSlide(); s.background={color:DARKBG};
// motif : trois cercles violets en haut à droite
s.addShape(pres.shapes.OVAL,{x:11.3,y:-0.9,w:2.6,h:2.6,fill:{color:PURPLE,transparency:25}});
s.addShape(pres.shapes.OVAL,{x:12.4,y:0.7,w:1.5,h:1.5,fill:{color:LPURPLE,transparency:55}});
s.addText("PROJET — VISUALISATION DE DONNÉES",{x:M,y:1.7,w:10,h:0.4,fontFace:BF,
  fontSize:14,bold:true,color:LPURPLE,charSpacing:3,margin:0});
s.addText([
  {text:"Jeux vidéo ",options:{color:WHITE}},
  {text:"&",options:{color:PURPLE}},
  {text:" Twitch",options:{color:WHITE}},
],{x:M,y:2.2,w:12,h:1.3,fontFace:HF,fontSize:60,bold:true,margin:0});
s.addText("Un assistant IA local pour explorer les corrélations entre la qualité des jeux et leur popularité sur Twitch",
  {x:M,y:3.7,w:11,h:0.9,fontFace:BF,fontSize:19,color:"D8D8DD",margin:0});
s.addText([
  {text:"Agent ReAct",options:{bold:true,color:LPURPLE}},
  {text:"  ·  llama 3.2 (Ollama)  ·  LangGraph  ·  Streamlit",options:{color:GREY}},
],{x:M,y:5.5,w:11,h:0.5,fontFace:BF,fontSize:15,margin:0});
s.addText("Florian Heme",{x:M,y:6.6,w:8,h:0.4,fontFace:BF,fontSize:15,bold:true,color:WHITE,margin:0});

// ════ SLIDE 2 — PROBLÉMATIQUE ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Problématique");
s.addText("Un bon jeu fait-il un bon stream ?",{x:M,y:1.4,w:7.4,h:0.9,fontFace:HF,
  fontSize:26,bold:true,color:PURPLE,margin:0});
s.addText([
  {text:"Les plateformes comme Twitch ont fait du visionnage de jeux un média de masse. ",options:{breakLine:true}},
  {text:"Mais ce qui rend un jeu populaire à regarder n'est pas forcément ce qui en fait un bon jeu.",options:{}},
],{x:M,y:2.4,w:6.9,h:1.4,fontFace:BF,fontSize:16,color:DARK,lineSpacingMultiple:1.15,margin:0});
const qs=[["🎯","Les genres les plus joués sont-ils les plus regardés ?"],
          ["⭐","Une bonne note Metacritic attire-t-elle les viewers ?"],
          ["📈","Quels jeux sont sous-exploités sur Twitch ?"]];
let yy=4.05;
qs.forEach(([ic,t])=>{
  s.addShape(pres.shapes.OVAL,{x:M,y:yy,w:0.5,h:0.5,fill:{color:CARD}});
  s.addText(ic,{x:M,y:yy,w:0.5,h:0.5,align:"center",valign:"middle",fontSize:16,margin:0});
  s.addText(t,{x:M+0.7,y:yy,w:6.3,h:0.5,fontFace:BF,fontSize:15,color:DARK,valign:"middle",margin:0});
  yy+=0.72;
});
// visuel : deux disques qui se croisent
s.addShape(pres.shapes.OVAL,{x:8.5,y:2.3,w:2.9,h:2.9,fill:{color:PURPLE,transparency:35}});
s.addShape(pres.shapes.OVAL,{x:9.9,y:2.3,w:2.9,h:2.9,fill:{color:LPURPLE,transparency:25}});
s.addText("Qualité\ndu jeu",{x:8.5,y:3.35,w:1.6,h:0.9,align:"center",valign:"middle",fontFace:BF,fontSize:13,bold:true,color:WHITE,margin:0});
s.addText("Popularité\nTwitch",{x:11.2,y:3.35,w:1.6,h:0.9,align:"center",valign:"middle",fontFace:BF,fontSize:13,bold:true,color:DARK,margin:0});
s.addText("?",{x:10.0,y:3.35,w:0.7,h:0.9,align:"center",valign:"middle",fontFace:HF,fontSize:30,bold:true,color:DARKBG,margin:0});
s.addText("Le projet cherche les liens entre ces deux mondes.",{x:8.5,y:5.4,w:4.3,h:0.5,align:"center",fontFace:BF,fontSize:12,italic:true,color:GREY,margin:0});

// ════ SLIDE 3 — LES DONNÉES ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Les données");
const rows=[
  [{text:"Dataset",options:{bold:true,color:WHITE,fill:{color:PURPLE}}},
   {text:"Source",options:{bold:true,color:WHITE,fill:{color:PURPLE}}},
   {text:"Volume",options:{bold:true,color:WHITE,fill:{color:PURPLE}}},
   {text:"Période",options:{bold:true,color:WHITE,fill:{color:PURPLE}}}],
  ["Ultimate Games Dataset","Kaggle","~15 000 jeux · 43 variables","1979–2026"],
  ["Top Games on Twitch","Kaggle","21 000 lignes · top 200/mois","2016–2024"],
  ["Twitch — agrégats globaux","Kaggle","105 mois (toile de fond)","2016–2024"],
];
s.addTable(rows,{x:M,y:1.5,w:8.0,colW:[2.5,1.3,2.7,1.5],rowH:[0.5,0.7,0.7,0.7],
  fontFace:BF,fontSize:13,color:DARK,valign:"middle",border:{type:"solid",color:"E3E0EE",pt:1},
  fill:{color:CARD},align:"left"});
// callouts à droite
const stats=[["2","datasets joints par nom de jeu"],["73 %","des entrées Twitch rattachées"],["2016-2024","période d'analyse commune"]];
let sy=1.6;
stats.forEach(([big,lab])=>{
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:9.1,y:sy,w:3.55,h:1.45,fill:{color:CARD},rectRadius:0.08,
    shadow:{type:"outer",color:"000000",blur:5,offset:2,angle:90,opacity:0.08}});
  s.addText(big,{x:9.3,y:sy+0.12,w:3.2,h:0.7,fontFace:HF,fontSize:32,bold:true,color:PURPLE,margin:0});
  s.addText(lab,{x:9.3,y:sy+0.82,w:3.2,h:0.5,fontFace:BF,fontSize:13,color:DARK,margin:0});
  sy+=1.7;
});

// ════ SLIDE — SURFACE D'ANALYSE ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Une large surface d'analyse");
s.addText("47 colonnes nettoyées : des dizaines de croisements possibles entre le profil des jeux et leur audience Twitch.",
  {x:M,y:1.35,w:12,h:0.6,fontFace:BF,fontSize:16,color:DARK,margin:0});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:M,y:2.15,w:5.9,h:2.55,fill:{color:CARD},rectRadius:0.08});
s.addText("12 catégories — pour regrouper",{x:M+0.3,y:2.3,w:5.4,h:0.4,fontFace:HF,fontSize:16,bold:true,color:PURPLE,margin:0});
s.addText("genre · mode (multi / solo) · décennie · style graphique · dimension 2D-3D · éditeur · développeur · thème · ESRB · niveau de note · niveau Metacritic",
  {x:M+0.3,y:2.8,w:5.4,h:1.7,fontFace:BF,fontSize:13.5,color:DARK,lineSpacingMultiple:1.2,margin:0});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:6.75,y:2.15,w:5.9,h:2.55,fill:{color:CARD},rectRadius:0.08});
s.addText("24 métriques — numériques",{x:7.05,y:2.3,w:5.4,h:0.4,fontFace:HF,fontSize:16,bold:true,color:PURPLE,margin:0});
s.addText("Metacritic · note joueurs · temps de jeu · engagement · popularité · bibliothèques · succès — et côté Twitch : heures regardées · pic de viewers · viewers moyens · longévité au classement",
  {x:7.05,y:2.8,w:5.4,h:1.7,fontFace:BF,fontSize:13.5,color:DARK,lineSpacingMultiple:1.2,margin:0});
s.addText("6 types de graphiques :",{x:M,y:5.05,w:12,h:0.4,fontFace:HF,fontSize:14,bold:true,color:DARK,margin:0});
const chips=["barres","nuage de points","courbe","camembert","histogramme","heatmap"];
let chx=M;
chips.forEach(c=>{
  const w=0.45+c.length*0.11;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:chx,y:5.5,w:w,h:0.45,fill:{color:PURPLE},rectRadius:0.22});
  s.addText(c,{x:chx,y:5.5,w:w,h:0.45,align:"center",valign:"middle",fontFace:BF,fontSize:12.5,bold:true,color:WHITE,margin:0});
  chx+=w+0.18;
});
s.addText("→ le tout interrogeable en langage naturel ; un pense-bête dans l'app rappelle les noms disponibles.",
  {x:M,y:6.2,w:12,h:0.5,fontFace:BF,fontSize:13.5,italic:true,color:GREY,margin:0});

// ════ SLIDE 4 — JOINTURE FLOUE ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Le défi technique : la jointure floue");
s.addText("Les titres ne correspondent jamais exactement entre les deux sources (casse, ponctuation, suffixes d'année, éditions).",
  {x:M,y:1.35,w:12,h:0.7,fontFace:BF,fontSize:16,color:DARK,margin:0});
// 3 étapes
const steps=[["Normalisation","« God of War (2018) » → « god of war »  ·  retrait années, éditions, ponctuation"],
             ["Appariement","correspondance exacte, puis floue (rapidfuzz, seuil 0,88)"],
             ["Garde-fou anti-suites","refus d'apparier un jeu et sa suite numérotée (chiffres arabes ET romains)"]];
let ty=2.25;
steps.forEach(([h,d],i)=>{
  badge(s,i+1,M,ty,0.5);
  s.addText(h,{x:M+0.7,y:ty-0.05,w:6.5,h:0.4,fontFace:HF,fontSize:16,bold:true,color:DARK,margin:0});
  s.addText(d,{x:M+0.7,y:ty+0.33,w:6.6,h:0.5,fontFace:BF,fontSize:12.5,color:GREY,margin:0});
  ty+=1.0;
});
// exemples ✓ / ✗ à droite
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:8.4,y:2.25,w:4.25,h:1.25,fill:{color:"EAF7EE"},rectRadius:0.08});
s.addText([{text:"✓  ",options:{color:"2E9E5B",bold:true}},{text:"« Mirrors Edge » ↔ « Mirror's Edge »",options:{color:DARK}}],
  {x:8.6,y:2.45,w:3.9,h:0.4,fontFace:BF,fontSize:13.5,margin:0});
s.addText("apparié (différence d'apostrophe)",{x:8.6,y:2.9,w:3.9,h:0.4,fontFace:BF,fontSize:11.5,italic:true,color:GREY,margin:0});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:8.4,y:3.7,w:4.25,h:1.25,fill:{color:"FBECEC"},rectRadius:0.08});
s.addText([{text:"✗  ",options:{color:"C0392B",bold:true}},{text:"« Portal » ↔ « Portal 2 »",options:{color:DARK}}],
  {x:8.6,y:3.9,w:3.9,h:0.4,fontFace:BF,fontSize:13.5,margin:0});
s.addText("rejeté (jeu ≠ sa suite)",{x:8.6,y:4.35,w:3.9,h:0.4,fontFace:BF,fontSize:11.5,italic:true,color:GREY,margin:0});
s.addText([{text:"Résultat : ",options:{bold:true,color:PURPLE}},
  {text:"73 % des entrées Twitch rattachées — le reste étant surtout des catégories non-jeux (Just Chatting, Poker…) et le biais du top 200.",options:{color:DARK}}],
  {x:M,y:5.7,w:12,h:0.9,fontFace:BF,fontSize:14,margin:0});

// ════ SLIDE 5 — ARCHITECTURE ════
s=pres.addSlide(); s.background={color:DARKBG};
title(s,"Architecture",WHITE);
s.addText("Boucle ReAct : l'agent raisonne, choisit un outil, observe le résultat, recommence.",
  {x:M,y:1.3,w:12,h:0.5,fontFace:BF,fontSize:15,color:"D8D8DD",margin:0});
function dbox(x,y,w,h,t,sub,fill,fg){
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w,h,fill:{color:fill},rectRadius:0.08});
  s.addText(t,{x,y:y+ (sub?0.12:0),w,h:sub?0.5:h,align:"center",valign:"middle",fontFace:HF,fontSize:15,bold:true,color:fg,margin:0});
  if(sub) s.addText(sub,{x,y:y+0.55,w,h:0.45,align:"center",fontFace:BF,fontSize:11,color:fg,margin:0});
}
function arrow(x,y,w){ s.addShape(pres.shapes.LINE,{x,y,w,h:0,line:{color:PURPLE,width:2.5,endArrowType:"triangle"}}); }
dbox(M,2.6,2.5,1.1,"Question","langage naturel","2A2A30",WHITE);
arrow(3.2,3.15,0.6);
dbox(3.85,2.6,2.9,1.1,"Agent ReAct","llama 3.2 · LangGraph",PURPLE,WHITE);
arrow(6.8,3.15,0.6);
dbox(7.45,2.6,5.2,1.1,"6 outils","search · top_n · twitch_stats · correlate · describe · plot","2A2A30",WHITE);
// data layer
s.addShape(pres.shapes.LINE,{x:10.05,y:3.7,w:0,h:0.55,line:{color:PURPLE,width:2.5,endArrowType:"triangle"}});
dbox(7.45,4.35,5.2,0.9,"Dataset joint  (merged.csv)",null,"2A2A30",LPURPLE);
// back to answer
dbox(M,5.7,12.0,1.0,"Réponse en français  +  graphique Plotly  —  rendus dans l'interface Streamlit",null,PURPLE,WHITE);

// ════ SLIDE 6 — LES 6 OUTILS ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Les 6 outils de l'agent");
const tools=[["search_games","Filtrer des jeux : genre, éditeur, note, tri"],
             ["top_n","Classer les meilleurs jeux ou genres/éditeurs"],
             ["twitch_stats","Métriques Twitch d'un jeu précis"],
             ["correlate","Corrélation de Pearson entre deux variables"],
             ["describe_data","Statistiques descriptives d'une colonne"],
             ["plot_chart","Générer un graphique Plotly (5 types)"]];
const cw=3.85, ch=1.55, gx=0.28, gy=0.35; let cx0=M, cy0=1.55;
tools.forEach((t,i)=>{
  const col=i%3, row=Math.floor(i/3);
  const x=cx0+col*(cw+gx), y=cy0+row*(ch+gy);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y,w:cw,h:ch,fill:{color:CARD},rectRadius:0.08,
    shadow:{type:"outer",color:"000000",blur:5,offset:2,angle:90,opacity:0.07}});
  s.addText(t[0],{x:x+0.25,y:y+0.2,w:cw-0.5,h:0.45,fontFace:"Courier New",fontSize:16,bold:true,color:PURPLE,margin:0});
  s.addText(t[1],{x:x+0.25,y:y+0.72,w:cw-0.5,h:0.7,fontFace:BF,fontSize:13,color:DARK,margin:0});
});

// ════ SLIDE 7 — LES 6 QUESTIONS ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Les 6 questions métier");
const qr=[
 [{text:"Question",options:{bold:true,color:WHITE,fill:{color:PURPLE}}},
  {text:"Outil",options:{bold:true,color:WHITE,fill:{color:PURPLE}}},
  {text:"Réponse obtenue",options:{bold:true,color:WHITE,fill:{color:PURPLE}}}],
 ["Q1 — Genres les plus regardés ?","top_n","Action puis Shooter dominent largement"],
 ["Q2 — Metacritic ↔ pic de viewers ?","correlate","Corrélation quasi nulle (r = 0,11)"],
 ["Q3 — Éditeurs dominants ?","top_n","Valve, Rockstar, EA en tête"],
 ["Q4 — Temps de jeu ↔ longévité ?","correlate","Corrélation positive modérée"],
 ["Q5 — Bien notés mais peu streamés ?","search_games","Des jeux 90+ quasi absents de Twitch"],
 ["Q6 — FPS vs RPG dans le temps ?","plot_chart","Les Shooters dominent, pic vers 2020-21"],
];
s.addTable(qr,{x:M,y:1.5,w:12,colW:[5.0,2.2,4.8],rowH:0.62,
  fontFace:BF,fontSize:13.5,color:DARK,valign:"middle",
  border:{type:"solid",color:"E3E0EE",pt:1},fill:{color:CARD}});

// ════ SLIDE 8 — RÉSULTAT Q1 ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Résultat phare — Q1 : heures regardées par genre");
s.addImage({path:"img/q1_genres.png",x:M,y:1.5,w:7.6,h:4.4});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:8.5,y:1.7,w:4.15,h:2.3,fill:{color:CARD},rectRadius:0.08});
s.addText("Ce qu'on observe",{x:8.7,y:1.85,w:3.8,h:0.4,fontFace:HF,fontSize:15,bold:true,color:PURPLE,margin:0});
s.addText([
 {text:"L'Action écrase tout (~63 Md d'heures), suivie des Shooters. ",options:{breakLine:true}},
 {text:"La hiérarchie des genres joués se retrouve largement sur Twitch.",options:{}},
],{x:8.7,y:2.35,w:3.8,h:1.5,fontFace:BF,fontSize:13.5,color:DARK,lineSpacingMultiple:1.1,margin:0});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:8.5,y:4.2,w:4.15,h:1.75,fill:{color:"FBF4E6"},rectRadius:0.08});
s.addText("⚠ Nuance",{x:8.7,y:4.32,w:3.8,h:0.4,fontFace:HF,fontSize:14,bold:true,color:"B8860B",margin:0});
s.addText("« Action » est le genre principal par défaut de presque tous les jeux : son poids est en partie un artefact à relativiser.",
  {x:8.7,y:4.74,w:3.8,h:1.1,fontFace:BF,fontSize:12.5,color:DARK,margin:0});

// ════ SLIDE 9 — CORRÉLATIONS ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Qualité ≠ popularité sur Twitch");
function statcard(x,r,lab,sub,col){
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:1.7,w:5.6,h:2.5,fill:{color:CARD},rectRadius:0.1,
    shadow:{type:"outer",color:"000000",blur:6,offset:2,angle:90,opacity:0.08}});
  s.addText(r,{x:x+0.3,y:1.9,w:5.0,h:1.2,fontFace:HF,fontSize:54,bold:true,color:col,margin:0});
  s.addText(lab,{x:x+0.3,y:3.15,w:5.0,h:0.5,fontFace:HF,fontSize:16,bold:true,color:DARK,margin:0});
  s.addText(sub,{x:x+0.3,y:3.6,w:5.0,h:0.5,fontFace:BF,fontSize:12.5,color:GREY,margin:0});
}
statcard(M,"r = 0,11","Q2 · Metacritic ↔ pic de viewers","corrélation très faible · n = 1674 jeux",PURPLE);
statcard(7.1,"r ≈ 0,5","Q4 · Temps de jeu ↔ longévité Twitch","corrélation positive modérée",DPURPLE);
s.addText([
 {text:"Lecture : ",options:{bold:true,color:PURPLE}},
 {text:"une bonne note ne prédit presque pas l'audience Twitch d'un jeu. En revanche, les jeux au contenu long (temps de jeu élevé) restent plus longtemps au classement — la rejouabilité compte plus que la critique.",options:{color:DARK}},
],{x:M,y:4.7,w:12,h:1.4,fontFace:BF,fontSize:15,lineSpacingMultiple:1.15,margin:0});

// ════ SLIDE — CONCENTRATION AUDIENCE ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Découverte : une audience ultra-concentrée");
s.addText("Quelques titres captent l'essentiel des heures regardées — une distribution en « loi de puissance ».",
  {x:M,y:1.35,w:12,h:0.6,fontFace:BF,fontSize:16,color:DARK,margin:0});
function cstat(x,big,lab){
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x,y:2.2,w:3.75,h:1.95,fill:{color:CARD},rectRadius:0.1,
    shadow:{type:"outer",color:"000000",blur:6,offset:2,angle:90,opacity:0.08}});
  s.addText(big,{x:x+0.25,y:2.4,w:3.3,h:0.85,fontFace:HF,fontSize:32,bold:true,color:PURPLE,margin:0});
  s.addText(lab,{x:x+0.25,y:3.28,w:3.3,h:0.75,fontFace:BF,fontSize:13,color:DARK,margin:0});
}
cstat(M,"5 jeux","dépassent à eux seuls 1 milliard d'heures regardées");
cstat(4.78,"≈ 7×","d'écart entre le 1er genre (Action) et le 2e (Shooter)");
cstat(8.9,"Top 200","seuls les jeux les plus streamés chaque mois sont suivis");
s.addText([
  {text:"Conséquence : ",options:{bold:true,color:PURPLE}},
  {text:"sans filtre, ces extrêmes écrasent tout graphique. D'où la fonction de zoom (plafonner les valeurs) ajoutée à l'assistant pour analyser le reste de la distribution.",options:{color:DARK}},
],{x:M,y:4.6,w:12,h:1.2,fontFace:BF,fontSize:15,lineSpacingMultiple:1.15,margin:0});

// ════ SLIDE 10 — HALLUCINATIONS ════
s=pres.addSlide(); s.background={color:DARKBG};
title(s,"Fiabilité : maîtriser les hallucinations",WHITE);
s.addText("Un modèle 3B local est rapide mais fragile. Trois garde-fous le disciplinent.",
  {x:M,y:1.3,w:12,h:0.5,fontFace:BF,fontSize:15,color:"D8D8DD",margin:0});
const mit=[["System prompt directif","Interdiction d'inventer des chiffres : toute donnée passe par un outil. Exemples de choix d'outil intégrés."],
           ["Neutralisation des arguments","Les valeurs « null » envoyées par le modèle sont nettoyées avant traitement."],
           ["Garde-fou post-graphique","Après un graphique, la sortie réelle de l'outil prime — fini les faux tableaux inventés."]];
let my=2.25;
mit.forEach(([h,d],i)=>{
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:M,y:my,w:12,h:1.3,fill:{color:"2A2A30"},rectRadius:0.08});
  badge(s,i+1,M+0.3,my+0.37,0.55);
  s.addText(h,{x:M+1.1,y:my+0.2,w:10.5,h:0.45,fontFace:HF,fontSize:17,bold:true,color:LPURPLE,margin:0});
  s.addText(d,{x:M+1.1,y:my+0.66,w:10.6,h:0.5,fontFace:BF,fontSize:13.5,color:"D8D8DD",margin:0});
  my+=1.5;
});

// ════ SLIDE — DURCISSEMENT DES OUTILS ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Durcir les outils pour un petit modèle");
s.addText("llama 3.2 (3B) commet des erreurs prévisibles. Plutôt que de les subir, les outils les rattrapent — fruit de tests itératifs sur l'app.",
  {x:M,y:1.35,w:12,h:0.6,fontFace:BF,fontSize:16,color:DARK,margin:0});
const fixes=[
 ["Nom de colonne inventé","year_of_release","résolu en release_year (correspondance par mots)"],
 ["Argument parasite","genre = \"null\"","neutralisé automatiquement"],
 ["Mauvais axe de filtrage","plafond posé sur la note","redirigé vers les heures regardées"],
 ["Nombre mal formaté","1,000,000,000","interprété comme 1 milliard"],
];
let fy=2.25;
fixes.forEach(([prob,bad,fix])=>{
  s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:M,y:fy,w:12,h:0.92,fill:{color:CARD},rectRadius:0.07});
  s.addText(prob,{x:M+0.3,y:fy,w:3.5,h:0.92,fontFace:HF,fontSize:14,bold:true,color:DARK,valign:"middle",margin:0});
  s.addText(bad,{x:M+3.9,y:fy,w:3.3,h:0.92,fontFace:"Courier New",fontSize:13,color:"C0392B",valign:"middle",margin:0});
  s.addText("→",{x:M+7.25,y:fy,w:0.4,h:0.92,align:"center",fontFace:HF,fontSize:18,bold:true,color:PURPLE,valign:"middle",margin:0});
  s.addText(fix,{x:M+7.75,y:fy,w:4.05,h:0.92,fontFace:BF,fontSize:13,color:"2E7D46",valign:"middle",margin:0});
  fy+=1.06;
});
s.addText("Résultat : une démo qui tient la route même quand le modèle hésite.",
  {x:M,y:6.7,w:12,h:0.4,fontFace:BF,fontSize:13.5,italic:true,color:GREY,margin:0});

// ════ SLIDE 11 — DÉMO ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Démonstration — l'application Streamlit");
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:M,y:1.6,w:5.9,h:4.3,fill:{color:CARD},rectRadius:0.1});
s.addText("💬  Assistant",{x:M+0.35,y:1.85,w:5.2,h:0.5,fontFace:HF,fontSize:20,bold:true,color:PURPLE,margin:0});
s.addText([
 {text:"Chat en langage naturel + étapes ReAct dépliables",options:{bullet:true,breakLine:true}},
 {text:"6 types de graphiques rendus dans la conversation",options:{bullet:true,breakLine:true}},
 {text:"Zoom / plafonnement des valeurs extrêmes",options:{bullet:true,breakLine:true}},
 {text:"Pense-bête des noms exploitables",options:{bullet:true,breakLine:true}},
 {text:"Boutons de questions d'exemple",options:{bullet:true}},
],{x:M+0.35,y:2.5,w:5.2,h:3.0,fontFace:BF,fontSize:14.5,color:DARK,lineSpacingMultiple:1.2,margin:0});
s.addShape(pres.shapes.ROUNDED_RECTANGLE,{x:6.8,y:1.6,w:5.85,h:4.3,fill:{color:CARD},rectRadius:0.1});
s.addText("📊  Tableau de bord",{x:7.15,y:1.85,w:5.2,h:0.5,fontFace:HF,fontSize:20,bold:true,color:PURPLE,margin:0});
s.addText([
 {text:"6 visualisations clés des questions métier",options:{bullet:true,breakLine:true}},
 {text:"Calculées directement sur les données",options:{bullet:true,breakLine:true}},
 {text:"Fonctionne même sans le modèle",options:{bullet:true,breakLine:true}},
 {text:"Idéal en ouverture de démo",options:{bullet:true}},
],{x:7.15,y:2.5,w:5.2,h:3.0,fontFace:BF,fontSize:15,color:DARK,lineSpacingMultiple:1.25,margin:0});
s.addText("→ Démonstration en direct",{x:M,y:6.25,w:12,h:0.5,align:"center",fontFace:HF,fontSize:18,bold:true,color:DARKBG,margin:0});

// ════ SLIDE 12 — LIMITES ════
s=pres.addSlide(); s.background={color:WHITE};
title(s,"Limites & perspectives");
s.addText("Limites",{x:M,y:1.4,w:5.8,h:0.5,fontFace:HF,fontSize:19,bold:true,color:PURPLE,margin:0});
s.addText([
 {text:"Biais du top 200 : seuls les jeux populaires sur Twitch sont couverts",options:{bullet:true,breakLine:true}},
 {text:"Décalage temporel entre sortie du jeu et pic Twitch",options:{bullet:true,breakLine:true}},
 {text:"Genre « principal » = 1er listé → biais en faveur de l'Action",options:{bullet:true,breakLine:true}},
 {text:"Modèle 3B : tool-calling imparfait sur questions complexes",options:{bullet:true}},
],{x:M,y:2.0,w:5.9,h:3.5,fontFace:BF,fontSize:14.5,color:DARK,lineSpacingMultiple:1.3,margin:0});
s.addText("Perspectives",{x:6.95,y:1.4,w:5.8,h:0.5,fontFace:HF,fontSize:19,bold:true,color:DPURPLE,margin:0});
s.addText([
 {text:"Passer à llama 3.1 (8B) pour un meilleur raisonnement",options:{bullet:true,breakLine:true}},
 {text:"Table d'alias manuels pour les jeux très streamés",options:{bullet:true,breakLine:true}},
 {text:"Exposer les outils via un serveur MCP",options:{bullet:true,breakLine:true}},
 {text:"Pondérer les genres au lieu du seul genre principal",options:{bullet:true}},
],{x:6.95,y:2.0,w:5.85,h:3.5,fontFace:BF,fontSize:14.5,color:DARK,lineSpacingMultiple:1.3,margin:0});

// ════ SLIDE 13 — CONCLUSION ════
s=pres.addSlide(); s.background={color:DARKBG};
s.addShape(pres.shapes.OVAL,{x:-1.0,y:5.4,w:3.2,h:3.2,fill:{color:PURPLE,transparency:35}});
s.addText("Conclusion",{x:M,y:1.4,w:12,h:0.9,fontFace:HF,fontSize:40,bold:true,color:WHITE,margin:0});
s.addText([
 {text:"Un assistant conversationnel ",options:{color:"D8D8DD"}},
 {text:"100 % local",options:{bold:true,color:LPURPLE}},
 {text:" qui croise jeux vidéo et Twitch, du nettoyage des données jusqu'à la visualisation.",options:{color:"D8D8DD"}},
],{x:M,y:2.5,w:11.5,h:1.0,fontFace:BF,fontSize:19,lineSpacingMultiple:1.15,margin:0});
const takeaways=[["Jointure floue robuste","73 % des entrées Twitch rattachées, faux positifs maîtrisés"],
                 ["Agent fiable","3 garde-fous contre les hallucinations d'un modèle 3B"],
                 ["Découverte clé","la qualité d'un jeu ne prédit pas sa popularité Twitch"]];
let cyy=3.8;
takeaways.forEach(([h,d],i)=>{
  badge(s,i+1,M,cyy,0.5,PURPLE,WHITE);
  s.addText([{text:h+"  ",options:{bold:true,color:WHITE}},{text:"— "+d,options:{color:"BcBcC4".toUpperCase()}}],
    {x:M+0.7,y:cyy,w:11.5,h:0.5,fontFace:BF,fontSize:15,valign:"middle",margin:0});
  cyy+=0.72;
});
s.addText("Merci  ·  questions ?",{x:M,y:6.4,w:11,h:0.5,fontFace:HF,fontSize:18,bold:true,color:LPURPLE,margin:0});

pres.writeFile({fileName:"Soutenance_Twitch_Games.pptx"}).then(f=>console.log("écrit:",f));
