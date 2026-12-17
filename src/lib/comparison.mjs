const escape=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')

// All series share a zero origin. Differences have their own symmetric scale.
export function comparisonModel(rows){
  const values=rows.flatMap(([,a,b])=>[a,b]).filter(v=>v!=null)
  if(!values.every(Number.isFinite))throw new TypeError('Expected finite comparison values')
  const points=rows.map(([label,a,b])=>({label,a,b,delta:a==null||b==null?null:b-a}))
  const low=Math.min(0,...values),high=Math.max(0,...values)
  const extent=Math.max(0,...points.map(p=>Math.abs(p.delta??0)))
  function mark(value,min,max){
    if(value==null)return null
    const scale=max-min||1
    return {origin:-min/scale*100,start:(Math.min(value,0)-min)/scale*100,width:Math.abs(value)/scale*100}
  }
  return points.map(p=>({...p,marks:[mark(p.a,low,high),mark(p.b,low,high),
    mark(p.delta,-extent||-1,extent||1)]}))
}

export function comparison({id,title,category,periods,rows,unit,format=String,mode='values',rowHref=null,metadata=null,
  difference='Change',directions='Decrease ← · 0 · → Increase'}){
  if(!/^[a-z][a-z0-9-]*$/.test(id))throw new TypeError('Invalid comparison ID')
  const points=comparisonModel(rows)
  const text=(v,change=false)=>v==null?'No data':(change&&v>0?'+':'')+escape(format(v,change))
  const bar=(mark,kind)=>mark
    ?'<span class="track '+kind+'" style="--origin:'+mark.origin+'%"><i style="left:'+mark.start+'%;width:'+mark.width+'%"></i></span>'
    :'<span class="track missing"></span>'
  const controls=[['values',unit],['delta',difference],['numbers','Table']].map(([key,label])=>
    '<label><input type="radio" name="'+id+'-view" value="'+key+'"'+(key===mode?' checked':'')+'><span>'+escape(label)+'</span></label>').join('')
  const header=[...periods,difference]
  return '<section class="comparison" aria-labelledby="'+id+'"><h2 id="'+id+'">'+escape(title)+'</h2>'+
    (!points.length?'<p>No matching records.</p>':
    '<fieldset><legend>Display for '+escape(title)+'</legend>'+controls+'</fieldset>'+
    '<p class="scale-values">Top bar · '+escape(periods[0])+' &nbsp; Bottom bar · '+escape(periods[1])+'</p>'+
    '<p class="scale-delta">'+escape(directions)+'</p>'+
    '<div class="table-wrap" role="region" aria-labelledby="'+id+'" tabindex="0"><table>'+
    '<caption>'+escape(title)+' · '+escape(unit)+'</caption><thead><tr><th scope="col">'+escape(category)+'</th>'+
    '<th aria-hidden="true" class="plot"></th>'+
    header.map(v=>'<th scope="col"><span>'+escape(v)+'</span></th>').join('')+
    '</tr></thead><tbody>'+points.map(({label,a,b,delta,marks},index)=>
      '<tr><th scope="row">'+(rowHref?'<a data-period href="'+escape(rowHref(index))+'">'+escape(label)+'</a>':escape(label))+'</th><td class="plot" aria-hidden="true">'+
      bar(marks[0],'before')+bar(marks[1],'after')+bar(marks[2],delta<0?'delta loss':'delta')+
      '</td><td>'+text(a)+(metadata?.(index,0)??'')+'</td><td>'+text(b)+(metadata?.(index,1)??'')+'</td><td>'+text(delta,true)+'</td></tr>').join('')+
    '</tbody></table></div>')+'</section>'
}
