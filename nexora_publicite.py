"""NEXORA Publicité: local promotional brief and MP4 rendering interface."""
from flask import Blueprint, render_template_string

ads = Blueprint("nexora_ads", __name__)

PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NEXORA Publicité</title>
<style>
body{background:#101522;color:#f4f6fb;font:16px system-ui;max-width:640px;margin:auto;padding:20px}
label{display:block;margin:14px 0 4px}input,textarea,select,button{box-sizing:border-box;width:100%;padding:12px;border-radius:8px;font:inherit}
input,textarea,select{background:#1b2435;color:white;border:1px solid #536078}button{background:#3978e8;color:white;border:0;margin-top:14px}a{color:#9fc2ff}video{width:100%;margin-top:12px}#status{white-space:pre-wrap}
</style>
<h1>NEXORA Publicité</h1><p>Prépare une courte publicité et lance un rendu vidéo expérimental.</p>
<form id="ad">
<label for="business">Nom du commerce</label><input id="business" required maxlength="100">
<label for="offer">Produit ou service</label><input id="offer" required maxlength="250">
<label for="contact">Contact ou adresse (facultatif)</label><input id="contact" maxlength="150">
<label for="mode">Style</label><select id="mode"><option value="cinema_realiste">Cinéma réaliste</option><option value="manga_animation">Manga / dessin animé</option></select>
<button type="submit" id="go">Créer la vidéo</button></form>
<p id="status" role="status"></p><video id="preview" controls hidden></video>
<a id="download" hidden download="nexora-publicite.mp4">Télécharger le MP4</a>
<p>Le rendu actuel est procédural 2D. Vérifie le résultat avant de le proposer à un client. Les textes fournis orientent le rendu sans garantie d'affichage exact. Aucun paiement n'est traité ici.</p>
<a href="/mobile">Retour à l'atelier</a>
<script>
const form=document.getElementById('ad'), statusEl=document.getElementById('status'), go=document.getElementById('go'), preview=document.getElementById('preview'), download=document.getElementById('download');
form.addEventListener('submit',async e=>{
e.preventDefault();go.disabled=true;preview.hidden=true;download.hidden=true;statusEl.textContent='Rendu en cours…';
const val=id=>document.getElementById(id).value.trim();
const idea='Publicité commerciale : '+val('business')+'. Offre : '+val('offer')+'. Contact : '+val('contact')+'. Présenter le commerce, son offre et un appel à agir.';
try{
const res=await fetch('/api/render',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({idea,mode:val('mode')==='manga_animation'?'manga_animation':'cinema_realiste'})});
const data=await res.json();if(!res.ok||!data.video_url)throw Error(data.error||'Rendu indisponible');
preview.src=data.video_url;preview.hidden=false;download.href=data.video_url;download.hidden=false;statusEl.textContent='Vidéo prête à vérifier.';
}catch(err){statusEl.textContent='Erreur : '+err.message;}finally{go.disabled=false;}
});
</script></html>"""

@ads.get("/publicite")
def publicite():
    return render_template_string(PAGE)
