(function(){
 const M=MultiStyle;
 M.register('apple-workbench',{mount(root,d){
 if(d.action)return;
 const card=document.createElement('div');card.className='warm-card';root.append(card);
 M.text(card,'warm-title',d.title,d.title_at);M.text(card,'warm-note',d.note,d.note_at)
 },seek:M.reveal})
})();
