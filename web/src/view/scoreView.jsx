// scoreView.jsx
import { defineComponent } from 'vue';

export const ScoreView = defineComponent({
  name: "ScoreView",

  props: {
    totalScore: Number,
    completedLevels: Array,
    leaderboard: Array,
    onBack: Function,
  },

  setup(props) {
    return () => (
      <div class="auth-wrap">
        <div class="bubble bubble1" />
        <div class="bubble bubble2" />
        <div class="bubble bubble3" />
        <div class="bubble bubble4" />

        <div style={{ position: "relative", zIndex: 1, width: "100%", maxWidth: "700px", padding: "40px" }}>

          {/* Back button */}
          <button class="auth-button" style={{ width: "auto", marginBottom: "24px" }} onClick={props.onBack}>
            ← Back
          </button>

          {/* Total score */}
          <div class="auth-card" style={{ marginBottom: "24px", textAlign: "center" }}>
            <div style={{ fontSize: "48px" }}>⭐</div>
            <h2 class="auth-title">Your Score <span>{props.totalScore ?? 0}</span></h2>
            <p class="auth-subtitle">Keep playing to earn more points!</p>
          </div>

          {/* Completed levels */}
          <div class="auth-card" style={{ marginBottom: "24px" }}>
            <h3 style={{ marginBottom: "16px", fontSize: "20px", fontWeight: "bold" }}>🗺️ Completed Levels</h3>
            {props.completedLevels && props.completedLevels.length > 0 ? (
              props.completedLevels.map((level) => (
                <div key={level.id} style={levelRow}>
                  <span style={{ fontWeight: "bold" }}>Level {level.id}</span>
                  <span style={{ color: "#6B7280" }}>{level.name}</span>
                  <span style={{ fontSize: "20px" }}>{"⭐".repeat(level.stars)}{"🌑".repeat(3 - level.stars)}</span>
                  <span style={{ fontWeight: "bold", color: "#FF6B6B" }}>{level.score} pts</span>
                </div>
              ))
            ) : (
              <p style={{ color: "#6B7280", textAlign: "center" }}>No levels completed yet. Start playing! 🎮</p>
            )}
          </div>

          {/* Leaderboard */}
          <div class="auth-card">
            <h3 style={{ marginBottom: "16px", fontSize: "20px", fontWeight: "bold" }}>🏆 Global Leaderboard</h3>
            {props.leaderboard && props.leaderboard.length > 0 ? (
              props.leaderboard.map((entry, index) => (
                <div key={index} style={{ ...levelRow, background: index === 0 ? "#FFF3B0" : index === 1 ? "#F3F4F6" : "white", borderRadius: "12px", padding: "10px 16px", marginBottom: "8px" }}>
                  <span style={{ fontSize: "22px" }}>
                    {index === 0 ? "🥇" : index === 1 ? "🥈" : index === 2 ? "🥉" : `#${index + 1}`}
                  </span>
                  <span style={{ fontWeight: "bold", flex: 1 }}>{entry.name}</span>
                  <span style={{ fontWeight: "bold", color: "#FF6B6B" }}>{entry.score} pts</span>
                </div>
              ))
            ) : (
              <p style={{ color: "#6B7280", textAlign: "center" }}>No scores yet. Be the first! 🚀</p>
            )}
          </div>

        </div>
      </div>
    );
  },
});

const levelRow = {
  display: "flex",
  alignItems: "center",
  justifyContent: "space-between",
  padding: "10px 0",
  borderBottom: "1px solid #F3F4F6",
  gap: "12px",
};