import { defineComponent, ref } from 'vue';

export const UsernameView = defineComponent({
  name: "UsernameView",

  props: {
    onSave: Function,
  },

  setup(props) {
    const displayName = ref("");
    const errorMessage = ref("");

    function handleSaveACB() {
      if (!displayName.value.trim()) {
        errorMessage.value = "Please enter a name!";
        return;
      }
      props.onSave(displayName.value.trim());
    }

    return () => (
      <div class="auth-wrap">
        <div class="bubble bubble1" />
        <div class="bubble bubble2" />
        <div class="bubble bubble3" />
        <div class="bubble bubble4" />

        <div class="activity-wrap">
          <div class="form">
            <div class="form-card auth-card">

              <div class="auth-logo">🐾</div>

              <h2 class="auth-title">
                Choose your <span>name!</span>
              </h2>

              <p class="auth-subtitle">
                This name will be shown on the global leaderboard.
              </p>

              <div class="input-group">
                <label>Display Name</label>
                <input
                  type="text"
                  placeholder="Enter your name"
                  value={displayName.value}
                  onInput={e => displayName.value = e.target.value}
                />
                {errorMessage.value && (
                  <span class="field-error">{errorMessage.value}</span>
                )}
              </div>

              <button class="auth-button primary" onClick={handleSaveACB}>
                🚀 Let's go!
              </button>

            </div>
          </div>
        </div>
      </div>
    );
  },
});