import { defineComponent } from "vue";

export const HowToPlayView = defineComponent({
  name: "HowToPlayView",

  props: {
    onBack: Function
  },

  setup(props) {
    return () => (
      <div className="how-wrap">
        <div className="how-card">
          <h1>🎮 How to Play</h1>

          <p>
            Welcome to CodaTrail! Your goal is to guide the character to the finish.
          </p>

          <div className="how-step">
            <h2>1. Choose a level</h2>
            <p>Start by choosing a level from the level page.</p>
            <p>As a new player, it's a good idea to start with the tutorial levels.</p>
            
          </div>

          
          <div className="how-step">
            <h2>2. Load your level</h2>
            <p>Once you have chosen a level, you will get a code to input on the CodaTrail device.</p>
            <p>Use the movement tiles to enter the code: forward, rotate left and rotate right.</p>
            <p>The level loads automatically when the full code has been entered.</p>
          </div>


          <div className="how-step">
            <h2>3. Place the tiles</h2>
            <p>Use the physical tiles to create a movement sequence.</p>
            <p>Put a tile in the sensor area. The selected action is shown in CURRENT.</p>

            <p>Use forward, rotate left, rotate right or loop tiles for different actions.</p>
            <p>Press the CONFIRM button to add the action to the sequence.</p>
          </div>

          <div className="how-step">
            <h2>4. Run your sequence</h2>
            <p>Remove the tile so CURRENT is empty, then press CONFIRM to run the sequence.</p>
          </div>

          <div className="how-step">
            <h2>5. Reach the goal</h2>
            <p>If the character reaches the goal, you complete the level.</p>
          </div>

          <button className="how-back-btn" onClick={props.onBack}>
            Back to Home
          </button>
        </div>
      </div>
    );
  }
});

export default HowToPlayView;
