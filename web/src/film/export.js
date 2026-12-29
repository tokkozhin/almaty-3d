import {scoreName,addScore,audioOptions} from './score.js'
import {Muxer,ArrayBufferTarget} from 'mp4-muxer'

// Время задаёт сценарий, даже когда на расчёт одного кадра уходит несколько секунд.
export async function encodeMP4(film,canvas,progress,signal){
  const {w:width,h:height,fps,frames}=film.film
  if(!globalThis.VideoEncoder||!globalThis.VideoFrame)throw new Error('Для MP4 откройте карту в браузере с WebCodecs, например Comet или Chrome.')
  const pixels=width*height,level=pixels>2073600?'34':fps>30?'2a':'28'
  let config
  for(const profile of ['6400','4d00','42e0']){
    const c={codec:'avc1.'+profile+level,width,height,framerate:fps,bitrate:Math.round(pixels*fps*.32),avc:{format:'avc'},latencyMode:'realtime'}
    if((await VideoEncoder.isConfigSupported(c)).supported){config=c;break}
  }
  if(!config)throw new Error('H.264 недоступен для этого размера. Выберите Full HD и 30 кадров/с.')
  const audio=film.film.soundtrack===scoreName?audioOptions:undefined
  const target=new ArrayBufferTarget(),mux=new Muxer({target,audio,video:{codec:'avc',width,height,frameRate:fps},fastStart:'in-memory'})
  let failure,started=false
  const encoder=new VideoEncoder({output:(chunk,meta)=>{try{mux.addVideoChunk(chunk,meta)}catch(e){failure=e}},error:e=>{failure=e}})
  const stamp=i=>Math.round(i*1e6/fps)
  try{
    encoder.configure(config)
    await film.start({browser:true});started=true
    if(canvas.width!==width||canvas.height!==height)throw new Error('Размер кадра изменился')
    for(let i=0;i<frames;i++){
      signal.throwIfAborted()
      if(failure)throw failure
      const {ok}=await film.frame(i)
      signal.throwIfAborted()
      if(!ok)throw new Error('Карта не успела загрузить данные кадра '+(i+1))
      const frame=new VideoFrame(canvas,{timestamp:stamp(i),duration:stamp(i+1)-stamp(i)})
      try{encoder.encode(frame,{keyFrame:i%(fps*2)===0})}finally{frame.close()}
      if(encoder.encodeQueueSize>6)await encoder.flush()
      progress(i+1,frames)
      await new Promise(resolve=>setTimeout(resolve,0))
    }
    await encoder.flush()
    if(failure)throw failure
    signal.throwIfAborted()
    if(audio)addScore(mux,frames/fps)
    mux.finalize()
    return new Blob([target.buffer],{type:'video/mp4'})
  }finally{
    if(encoder.state!=='closed')encoder.close()
    if(started)film.stop()
  }
}
