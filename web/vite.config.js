import {defineConfig} from 'vite';import {studio} from './studio.mjs';
// districts/ лежит рядом с web/: описания районов и штучные детали читаются оттуда
export default defineConfig({base:'./',plugins:[studio()],server:{fs:{allow:['..']}},build:{target:'es2022',assetsInlineLimit:1000000,chunkSizeWarningLimit:2000}});
