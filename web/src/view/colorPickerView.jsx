
import { defineComponent } from 'vue';

const COLORS = [
  { id: "red",    label: "🔴 Fire",    hex: "#FF6B6B" },
  { id: "blue",   label: "🔵 Ocean",   hex: "#60B4FF" },
  { id: "green",  label: "🟢 Forest",  hex: "#34D399" },
  { id: "yellow", label: "🟡 Sun",     hex: "#FFD93D" },
  { id: "purple", label: "🟣 Galaxy",  hex: "#A78BFA" },
  { id: "orange", label: "🟠 Lava",    hex: "#FF8E53" },
];

export const ColorPickerView = defineComponent({
  name: "ColorPickerView",

  props: {
    selectedColor: String,
    onSelectColor: Function,
    onSave: Function,
    onBack: Function,
  },

  setup(props) {
    return () => (
      <div class="auth-wrap">
        <div class="bubble bubble1" />
        <div class="bubble bubble2" />
        <div class="bubble bubble3" />
        <div class="bubble bubble4" />

        <div class="activity-wrap">
          <div class="form">
            <div class="form-card auth-card">

              <div class="auth-logo">🤖</div>

              <h2 class="auth-title">
                Pick your <span>color!</span>
              </h2>

              <p class="auth-subtitle">
                Choose the color of your robot character!
              </p>

              {/* Color grid */}
              <div style={colorGrid}>
                {COLORS.map((color) => (
                  <button
                    key={color.id}
                    onClick={() => props.onSelectColor(color.id)}
                    style={{
                      ...colorBtn,
                      background: color.hex,
                      border: props.selectedColor === color.id
                        ? "4px solid #1F2937"
                        : "4px solid transparent",
                      transform: props.selectedColor === color.id
                        ? "scale(1.15)"
                        : "scale(1)",
                    }}
                    title={color.label}
                  >
                    {props.selectedColor === color.id && (
                      <span style={{ fontSize: "24px" }}>✓</span>
                    )}
                  </button>
                ))}
              </div>

              {/* Selected label */}
              {props.selectedColor && (
                <p style={{ textAlign: "center", fontWeight: "bold", marginBottom: "16px" }}>
                  {COLORS.find(c => c.id === props.selectedColor)?.label}
                </p>
              )}

              <button class="auth-button primary" onClick={props.onSave} disabled={!props.selectedColor}>
                🚀 Save Color!
              </button>

              <button class="auth-button" onClick={props.onBack} style={{ marginTop: "8px" }}>
                ← Back
              </button>

            </div>
          </div>
        </div>
      </div>
    );
  },
});

const colorGrid = {
  display: "grid",
  gridTemplateColumns: "repeat(3, 1fr)",
  gap: "16px",
  marginBottom: "20px",
  justifyItems: "center",
};

const colorBtn = {
  width: "80px",
  height: "80px",
  borderRadius: "50%",
  cursor: "pointer",
  transition: "transform 0.2s, border 0.2s",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  color: "white",
  fontWeight: "bold",
  boxShadow: "0 4px 12px rgba(0,0,0,0.15)",
};