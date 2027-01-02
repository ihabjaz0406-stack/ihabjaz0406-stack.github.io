document.addEventListener("click",function(ev){
  var b=ev.target.closest("[data-lang-btn]");
  document.querySelectorAll(".lang-menu").forEach(function(m){ if(!b||!b.parentElement.contains(m)) m.hidden=true; });
  if(b){var m=b.parentElement.querySelector(".lang-menu"); m.hidden=!m.hidden; b.setAttribute("aria-expanded",String(!m.hidden));}
});
document.addEventListener("submit",function(ev){
  var f=ev.target.closest("[data-lookup]"); if(!f) return; ev.preventDefault();
  var ref=(new FormData(f)).get("ref")||"";
  var b=window.SSStore?window.SSStore.find(ref):null;
  var box=document.querySelector("[data-result]"), none=document.querySelector("[data-none]");
  if(b){box.hidden=false;none.hidden=true;box.innerHTML="<b>"+b.reference+"</b><br>"+(b.trip||"")+"<br>"+(b.date||"")+"<br>"+(b.adults||0)+" + "+(b.children||0);}
  else{box.hidden=true;none.hidden=false;}
});