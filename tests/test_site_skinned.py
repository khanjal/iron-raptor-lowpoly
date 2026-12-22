"""Rigged models in the viewer, with the real three.js of site/vendor (needs Node): every part can be tapped, posed as it is, and a clip never leaves the picture."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"
NODE = shutil.which("node")
ADDONS = {"three/addons/loaders/GLTFLoader.js": "GLTFLoader", "three/addons/controls/OrbitControls.js": "OrbitControls"}

# A figure 2 m tall in a rig: its mesh is drawn around the origin and the bones lift it, so bones that were not updated yet put it a meter too low.
# In the clip "Swim" the upper half trails 3 m behind.
RUN = """
import * as THREE from './three.mjs';
import { Viewer } from './viewer.mjs';
const canvasContext = new Proxy({}, { get: () => () => ({ addColorStop() {} }), set: () => true });
globalThis.document = { createElement: () => ({ getContext: () => canvasContext }) };

function figure() {
  const geometry = new THREE.BoxGeometry(0.5, 2, 0.5, 1, 4, 1), n = geometry.attributes.position.count;
  const index = new Uint16Array(n * 4), weight = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { index[i * 4] = geometry.attributes.position.getY(i) > 0.1 ? 1 : 0; weight[i * 4] = 1; }
  geometry.setAttribute('skinIndex', new THREE.BufferAttribute(index, 4));
  geometry.setAttribute('skinWeight', new THREE.BufferAttribute(weight, 4));
  const mesh = new THREE.SkinnedMesh(geometry, new THREE.MeshStandardMaterial());
  const legs = new THREE.Bone(), chest = new THREE.Bone();
  legs.name = 'legs'; chest.name = 'chest';
  legs.position.y = 1;
  legs.add(chest);
  mesh.bind(new THREE.Skeleton([legs, chest], [new THREE.Matrix4(), new THREE.Matrix4()]), new THREE.Matrix4());
  const scene = new THREE.Group();
  scene.add(mesh, legs);                        // the mesh before its bones, as in the exported files
  const still = [0, 0, 0], back = [0, 0, -3];
  const track = (...at) => new THREE.VectorKeyframeTrack('chest.position', [0, 1, 2], at.flat());
  return { scene, animations: [new THREE.AnimationClip('Idle', 2, [track(still, still, still)]), new THREE.AnimationClip('Swim', 2, [track(still, back, still)])] };
}

const viewer = Object.create(Viewer.prototype);
Object.assign(viewer, { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(35, 1, 0.01, 2000), ray: new THREE.Raycaster(), pointer: new THREE.Vector2(),
  canvas: { style: {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 400, height: 400 }) }, controls: { target: new THREE.Vector3(), update() {} },
  glow: [], ambient: [], lights: [], parts: {}, options: {}, listed: new Set(), actions: {}, free: 1, speed: 1, playing: false, lightsOn: true, evenLight: false });
globalThis.nextModel = figure();
await viewer.load({ glb: '', size: [0.5, 2, 0.5], rigged: true, type: 'people', clips: ['Idle', 'Swim'] });

const draw = () => { viewer.scene.updateMatrixWorld(true); viewer.camera.lookAt(viewer.controls.target); viewer.camera.updateMatrixWorld(); };
const screen = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(viewer.camera); return [p.x, p.y]; };
const tap = (x, y, z) => { const [a, b] = screen(x, y, z); return !!viewer._hitAt({ clientX: (a + 1) * 200, clientY: (1 - b) * 200 }); };
draw();
const out = { paused: viewer.mixer.timeScale, clip: viewer.clip, legs: tap(0, 0.3, 0), chest: tap(0, 1.7, 0), beside: tap(1.2, 1.7, 0) };
viewer.setClip('Swim', 0);
viewer.actions.Idle.stop();
viewer.actions.Swim.time = 1;
viewer.mixer.update(0);
draw();
const mesh = viewer.root.children[0];
Object.assign(out, { chestMoved: tap(0, 1.7, -3), chestGone: tap(0, 1.9, 0.2), culled: mesh.frustumCulled });
out.inPicture = [-0.25, 0.25].every((x) => [1.2, 2].every((y) => [-3.25, 3.25].every((z) => screen(x, y, z).every((v) => Math.abs(v) < 1))));
const skeleton = mesh.skeleton;
out.boneTexture = !!skeleton.computeBoneTexture().boneTexture;
viewer._clear();
out.boneTextureLeft = skeleton.boneTexture !== null;
process.stdout.write(JSON.stringify(out));
"""


@unittest.skipUnless(NODE, "node is not installed")
class Skinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        viewer = (SITE / "viewer.js").read_text(encoding="utf-8")
        for path, name in ADDONS.items():       # neither is needed: the model is made here and the camera is set by the viewer
            line = f"import {{ {name} }} from '{path}';"
            assert line in viewer, line
            viewer = viewer.replace(line, f"class {name} {{ async loadAsync() {{ return globalThis.nextModel; }} }}")
        viewer = viewer.replace("from 'three'", "from './three.mjs'").replace("'./framing.js'", "'./framing.mjs'")
        with tempfile.TemporaryDirectory() as folder:       # .mjs: an older Node takes a .js file outside a package for CommonJS
            here = Path(folder)
            shutil.copyfile(SITE / "vendor" / "three" / "build" / "three.module.js", here / "three.mjs")
            shutil.copyfile(SITE / "framing.js", here / "framing.mjs")
            (here / "viewer.mjs").write_text(viewer, encoding="utf-8")
            (here / "run.mjs").write_text(RUN, encoding="utf-8")
            run = subprocess.run([NODE, "run.mjs"], cwd=here, capture_output=True, encoding="utf-8", check=False)
        if run.returncode:
            raise AssertionError(run.stderr[-1500:])
        cls.out = json.loads(run.stdout)

    def test_the_whole_body_can_be_tapped(self):
        self.assertTrue(self.out["legs"])
        self.assertTrue(self.out["chest"])
        self.assertFalse(self.out["beside"])

    def test_a_limb_can_be_tapped_where_the_clip_has_moved_it(self):
        self.assertTrue(self.out["chestMoved"])
        self.assertFalse(self.out["chestGone"])

    def test_what_a_clip_moves_is_drawn_and_stays_in_the_picture(self):
        self.assertFalse(self.out["culled"])
        self.assertTrue(self.out["inPicture"])

    def test_a_model_opened_while_paused_stays_paused_in_its_first_clip(self):
        self.assertEqual((0, "Idle"), (self.out["paused"], self.out["clip"]))

    def test_the_bone_texture_goes_with_the_model(self):
        self.assertTrue(self.out["boneTexture"])
        self.assertFalse(self.out["boneTextureLeft"])


if __name__ == "__main__":
    unittest.main()
