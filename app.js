"use strict";
const $=id=>document.getElementById(id);
let config,stage=0,previous="",busy=false;
const ids=["mode","exercise","problem","code","reflection","consent","reset"];
function render(){
 $("ladder").replaceChildren();
 config.stages.forEach((name,i)=>{let li=document.createElement("li");li.className=i<stage?"done":i===stage?"current":"";li.textContent=(i<stage?"✓ ":"")+name;$("ladder").append(li);});
 $("hintBtn").disabled=busy||stage>=4||($("mode").value==="ai"&&!config.ai_enabled);
 $("hintBtn").textContent=busy?"Thinking…":stage>=4?"Ladder complete ✓":stage===0?"Get first hint →":"Get next hint →";
 ids.forEach(id=>$(id).disabled=busy);
}
function reset(){
 stage=0;previous="";$("history").replaceChildren();$("empty").hidden=false;$("error").textContent="";$("reflection").value="";$("consent").checked=false;
 let demo=$("mode").value==="demo";$("practice").hidden=!demo;$("custom").hidden=demo;$("badge").textContent=demo?"Offline practice":"AI coach";
 if(demo){const ex=config.exercises[$("exercise").value];$("problemText").textContent=ex.problem;$("code").value=ex.starter;}
 else{$("code").value="";$("problem").value="";if(!config.ai_enabled)$("error").textContent="Set OPENAI_API_KEY on the server to enable AI coaching. Offline practice is available now.";}
 render();
}
async function requestHint(){
 if(busy||stage>=4)return;
 $("error").textContent="";
 let current=JSON.stringify(["problem","code","reflection"].map(id=>$(id).value.trim()));
 if($("reflection").value.trim().length<8){$("error").textContent="Describe what you tried in at least 8 characters.";return;}
 if(previous===current){$("error").textContent="Revise your code or explain a new idea before asking for another hint.";return;}
 let body={stage,mode:$("mode").value,exercise:$("exercise").value,code:$("code").value,problem:$("problem").value,reflection:$("reflection").value,consent:$("consent").checked};
 busy=true;render();
 try{let response=await fetch("/api/hint",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});let result=await response.json();if(!response.ok)throw Error(result.error||"Hint unavailable.");
 let card=document.createElement("article");card.className="hint";let title=document.createElement("strong");title.textContent="HINT "+(stage+1)+" · "+result.stage;let text=document.createElement("p");text.textContent=result.hint;card.append(title,text);if(result.observation){let obs=document.createElement("small");obs.textContent=result.observation;card.append(obs);}$("history").append(card);$("empty").hidden=true;stage++;previous=current;
 }catch(e){$("error").textContent=e.message;}finally{busy=false;render();}
}
async function init(){
 try{let res=await fetch("/api/config");if(!res.ok)throw Error("Could not load settings.");config=await res.json();for(let [key,ex] of Object.entries(config.exercises)){let option=document.createElement("option");option.value=key;option.textContent=ex.title;$("exercise").append(option);}
 $("mode").addEventListener("change",reset);$("exercise").addEventListener("change",reset);$("reset").addEventListener("click",()=>{if(confirm("Discard this session?"))reset();});$("hintBtn").addEventListener("click",requestHint);$("code").addEventListener("keydown",e=>{if(e.key==="Tab"){e.preventDefault();e.target.setRangeText("    ",e.target.selectionStart,e.target.selectionEnd,"end");}});reset();
 }catch(e){$("error").textContent=e.message;$("hintBtn").disabled=true;}
}
init();
