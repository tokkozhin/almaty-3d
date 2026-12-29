import {Muxer,ArrayBufferTarget} from 'mp4-muxer'
import source from './almaty-dawn.aac?inline'

export const scoreName='almaty-dawn'
export const audioOptions={codec:'aac',numberOfChannels:2,sampleRate:48000}

// Встроенная дорожка AAC-LC. Для просмотра и экспорта используем одни и те же пакеты.
let packets,preview
function readPackets(){
  const bytes=Uint8Array.from(atob(source.split(',')[1]),c=>c.charCodeAt(0))
  const result=[]
  for(let i=0;i<bytes.length;){
    const size=((bytes[i+3]&3)<<11)|(bytes[i+4]<<3)|(bytes[i+5]>>5)
    if(bytes[i]!==255||bytes[i+1]!==241||bytes[i+2]!==76||size<=7||i+size>bytes.length)
      throw new Error('Повреждена звуковая дорожка')
    if(i>0)result.push(bytes.subarray(i+7,i+size)) // первый пакет — задержка кодировщика FFmpeg
    i+=size
  }
  return result
}

export function addScore(mux,seconds){
  packets??=readPackets()
  const end=Math.round(seconds*1e6)
  const stamp=i=>Math.round(i*1024*1e6/audioOptions.sampleRate)
  for(let i=0;i<packets.length&&stamp(i)<end;i++){
    const start=stamp(i)
    mux.addAudioChunkRaw(packets[i],'key',start,Math.min(stamp(i+1),end)-start)
  }
}

export function scorePlayer(time){
  if(!preview){
    const target=new ArrayBufferTarget()
    const mux=new Muxer({target,audio:audioOptions,fastStart:'in-memory'})
    addScore(mux,Infinity)
    mux.finalize()
    preview=new Audio(URL.createObjectURL(new Blob([target.buffer],{type:'audio/mp4'})))
  }
  return time<packets.length*1024/audioOptions.sampleRate?preview:null
}
