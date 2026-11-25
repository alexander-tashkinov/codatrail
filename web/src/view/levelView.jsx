import { defineComponent } from "vue";

export const LevelView = defineComponent({
  props: {
    levels: Array,
    onSelectLevel: Function,
    onGoHome: Function
  },

  setup(props) {
    return () => (
      <div className="level-wrap">
        <div className="bubble bubble1"></div>
        <div className="bubble bubble2"></div>
        <div className="bubble bubble3"></div>
        <div className="bubble bubble4"></div>

        <header className="level-header">
          <img
            className="page-logo-img"
            src="/CODATRAIL_TEXT.png"
            alt="CodaTrail "
          />

          <div className="back-stack">
            <span className="back-text">Back To Home</span>
            <button className="level-back" onClick={props.onGoHome}>
              ←
            </button>
          </div>
        </header>

        <h1 className="level-title">
          Choose <span>Level</span>
        </h1>

        <p className="level-subtitle">
          Pick a level to start playing.
        </p>

        <div className="level-grid">
          {props.levels.map((level, index) => (
            <button
              key={level.id}
              className="level-card"
              onClick={() => props.onSelectLevel(level.id)}
            >
              <span className="level-number">{index + 1}</span>
              {level.name}
            </button>
          ))}
        </div>
      </div>
    );
  }
});