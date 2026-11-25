import { defineComponent } from "vue";

export const ProfileView = defineComponent({
  name: "ProfileView",

  props: {
    user: Object,
    profileKey: String,
    completedLevels: Number,
    totalStars: Number,
    totalScore: Number,
    isLoading: Boolean,
    errorMessage: String,
    onSignOut: Function,
    onGoHome: Function,
  },

  setup(props) {
    return () => (
      <div className="auth-wrap">
        <div className="profile-card">

          <h1 className="profile-title">
            My <span>Profile</span>
          </h1>

          <p className="profile-subtitle">
            Track your progress and stats
          </p>

          {props.isLoading && (
            <p className="profile-subtitle">Loading profile...</p>
          )}

          {props.errorMessage && (
            <div className="error-message">{props.errorMessage}</div>
          )}

          {!props.isLoading && !props.errorMessage && props.user && (
            <>
              <div className="profile-user-box">
                {props.user.photoURL ? (
                  <img className="profile-avatar" src={props.user.photoURL} alt="Profile" />
                ) : (
                  <div className="profile-avatar-letter">
                    {(props.user.displayName || props.user.email || "U").charAt(0).toUpperCase()}
                  </div>
                )}

                <div>
                  <h2 className="profile-name">
                    {props.user.displayName || "No name"}
                  </h2>
                  <p className="profile-email">{props.user.email}</p>
                  <p className="profile-code">Game Code: {props.profileKey ?? "Loading..."}</p>
                </div>
              </div>

              <div className="profile-stats-grid">
                <div className="profile-stat blue">
                  <span>🎮</span>
                  <h3>{props.completedLevels}</h3>
                  <p>Completed Levels</p>
                </div>

                <div className="profile-stat yellow">
                  <span>⭐</span>
                  <h3>{props.totalStars}</h3>
                  <p>Total Stars</p>
                </div>

                <div className="profile-stat green">
                  <span>🏆</span>
                  <h3>{props.totalScore}</h3>
                  <p>Total Score</p>
                </div>
              </div>
            </>
          )}

          <button className="auth-button primary" onClick={props.onGoHome}>
            Back to Home
          </button>

          <button className="auth-button" onClick={props.onSignOut}>
            Log Out
          </button>

        </div>
      </div>
    );
  },
});

export default ProfileView;