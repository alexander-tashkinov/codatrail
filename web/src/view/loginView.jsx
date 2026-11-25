// loginView.jsx
export function LoginView(props) {

    function accountWithEmailACB(event) {
        props.onEmailChange(event.target.value);
    }

    function passwordForEmailACB(event) {
        props.onPasswordChange(event.target.value);
    }

    function handleMainActionACB() {
        if (props.isSignUpMode) {
            props.onSignUp();
        } else {
            props.onSignIn();
        }
    }

    return (
        <div class="auth-wrap">
            <div class="bubble bubble1" />
            <div class="bubble bubble2" />
            <div class="bubble bubble3" />
            <div class="bubble bubble4" />

            <div class="activity-wrap">
                <div class="form">
                    <div class="form-card auth-card">

                        <div class="auth-logo">🎮</div>

                        <h2 class="auth-title">
                            {props.isSignUpMode ? "Create" : "Welcome"}
                            <span>{props.isSignUpMode ? " account!" : " back!"}</span>
                        </h2>

                        <p class="auth-subtitle">
                            {props.isSignUpMode
                                ? "Join CodaTrail and start coding!"
                                : "Sign in to continue your adventure!"}
                        </p>

                        {props.errorMessage && (
                            <div class="error-message">{props.errorMessage}</div>
                        )}

                        {props.successMessage && (
                            <div class="success-message">{props.successMessage}</div>
                        )}

                        <div class="input-group">
                            <label htmlFor="email">Email</label>
                            <input
                                id="email"
                                type="email"
                                placeholder="Enter your email"
                                value={props.email || ""}
                                onInput={accountWithEmailACB}
                                class={props.emailError ? "input-error" : ""}
                            />
                            {props.emailError && (
                                <span class="field-error">{props.emailError}</span>
                            )}
                        </div>

                        <div class="input-group">
                            <label htmlFor="password">Password</label>
                            <input
                                id="password"
                                type="password"
                                placeholder="Enter your password"
                                value={props.password || ""}
                                onInput={passwordForEmailACB}
                                class={props.passwordError ? "input-error" : ""}
                            />
                            {props.passwordError && (
                                <span class="field-error">{props.passwordError}</span>
                            )}
                        </div>

                        <button
                            class="auth-button primary"
                            onClick={handleMainActionACB}
                            disabled={props.isLoading}
                        >
                            {props.isLoading
                                ? "Loading..."
                                : props.isSignUpMode
                                    ? "🚀 Sign Up"
                                    : "🚀 Sign In"}
                        </button>

                        <button
                            class="auth-button google"
                            onClick={props.onGoogleSignIn}
                            disabled={props.isLoading}
                        >
                            🌐 Sign In with Google
                        </button>

                        <button
                            class="auth-button"
                            onClick={props.onForgotPassword}
                            disabled={props.isLoading}
                        >
                            🔑 Reset Password
                        </button>

                        <div class="auth-links">
                            <a
                                href="#"
                                onClick={function (e) {
                                    e.preventDefault();
                                    props.onToggleMode();
                                }}
                                class="link"
                            >
                                {props.isSignUpMode
                                    ? "Already have an account? Sign In"
                                    : "Don't have an account? Sign Up"}
                            </a>
                        </div>

                    </div>
                </div>
            </div>
        </div>
    );
}