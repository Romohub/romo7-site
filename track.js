/* Click events: forwards to dataLayer / Plausible / GA if present. */
document.addEventListener('click',function(e){var a=e.target.closest('[data-track]');if(!a)return;var n=a.getAttribute('data-track');
window.dataLayer=window.dataLayer||[];window.dataLayer.push({event:n});
if(window.plausible)plausible(n);if(window.gtag)gtag('event',n);});
