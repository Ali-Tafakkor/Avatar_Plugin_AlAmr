import type { Group } from 'three';
import type { HybridRuntime } from '../../آواتار/dist/hybrid.js';
import type { AvatarPalette } from '../../avatar-lab/src/avatar-palette';
export function mountAva(runtime:HybridRuntime, scene:Group):{
  update(turntable?:boolean,deltaSeconds?:number):void; set(palette:AvatarPalette):void; setClay(enabled:boolean):void; dispose():void;
};
export function disposeAva(scene:Group):void;
