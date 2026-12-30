// A group that never moves. Three.js recomputes the matrices of a default group and of everything inside it on every render, thousands of products per frame;
// here a matrix is computed once, when something is added. A child that does move keeps matrixAutoUpdate and is updated as usual.
const mark=e=>{e.child.matrixWorldNeedsUpdate=true}
export function still(group){group.updateMatrix();group.matrixAutoUpdate=false;group.updateMatrixWorld(true);group.addEventListener('childadded',mark);return group}
