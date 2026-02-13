import Phaser from "phaser";

const TILE_SIZE = 56;

class RetroScene extends Phaser.Scene {
  constructor() {
    super("retro-scene");
    this.gameState = null;
  }

  setState(nextState) {
    this.gameState = nextState;
    this.renderState();
  }

  create() {
    this.gridLayer = this.add.layer();
    this.unitLayer = this.add.layer();
    this.renderState();
  }

  renderState() {
    if (!this.gridLayer || !this.unitLayer || !this.gameState) {
      return;
    }

    this.gridLayer.removeAll(true);
    this.unitLayer.removeAll(true);

    const world = this.gameState.world;
    this.scale.resize(world.width * TILE_SIZE, world.height * TILE_SIZE);

    for (const tile of world.tiles) {
      const [x, y] = tile.position;
      const tileColor = tile.owner ? 0x324f7d : 0x1f2937;
      const rectangle = this.add.rectangle(
        x * TILE_SIZE + TILE_SIZE / 2,
        y * TILE_SIZE + TILE_SIZE / 2,
        TILE_SIZE - 2,
        TILE_SIZE - 2,
        tileColor,
      );
      rectangle.setStrokeStyle(1, 0x475569);
      this.gridLayer.add(rectangle);
    }

    for (const unit of world.units) {
      const [x, y] = unit.position;
      const color = unit.owner === "Rome" ? 0xf59e0b : 0x38bdf8;
      const token = this.add.circle(
        x * TILE_SIZE + TILE_SIZE / 2,
        y * TILE_SIZE + TILE_SIZE / 2,
        TILE_SIZE * 0.25,
        color,
      );
      this.unitLayer.add(token);
      this.unitLayer.add(
        this.add
          .text(token.x - 5, token.y - 8, String(unit.id), {
            fontSize: "12px",
            color: "#ffffff",
          })
          .setDepth(2),
      );
    }
  }
}

export function createPhaserGame(container, initialState) {
  const scene = new RetroScene();
  const game = new Phaser.Game({
    type: Phaser.CANVAS,
    parent: container,
    width: 640,
    height: 360,
    backgroundColor: "#0f172a",
    scene,
  });

  if (initialState) {
    scene.setState(initialState);
  }

  return {
    updateState(nextState) {
      scene.setState(nextState);
    },
    destroy() {
      game.destroy(true);
    },
  };
}
