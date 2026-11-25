import { defineComponent } from "vue";

export const TutorialView = defineComponent({
  name: "TutorialView",

  props: {
    tutorials: Array,
    onGoHome: Function,
    onSelectTutorial: Function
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
          Choose <span>Tutorial!</span>
        </h1>

        <p className="level-subtitle">
          Pick a tutorial to start learning!
        </p>

        <div className="level-grid">
          {props.tutorials.map((tutorial) => (
            <button
              key={tutorial.id}
              className="level-card"
              onClick={() => props.onSelectTutorial(tutorial.id)}
            >
              {tutorial.name}
            </button>
          ))}
        </div>
      </div>
    );
  }
});