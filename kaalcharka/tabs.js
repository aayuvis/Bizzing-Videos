(()=>{const $=i=>document.getElementById(i),go=()=>{const a=location.hash==='#analytics';$('v-yt').hidden=a;$('v-an').hidden=!a;[...$('nav').children].forEach((n,i)=>i===+a?n.setAttribute('aria-current','page'):n.removeAttribute('aria-current'))};
addEventListener('hashchange',go);go();$('mx').onclick=()=>$('manual').hidden=true})();
