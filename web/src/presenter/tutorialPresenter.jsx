import { defineComponent, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { TutorialView } from "../view/tutorialView.jsx";
import { initAuthListener } from "../firebase/firebaseAuth.js";

const state = reactive({
  user: null,

  tutorials: [
    { id: "tutorial1.txt", name: "Tutorial 1 - Basic movement" },
    { id: "tutorial2.txt", name: "Tutorial 2 - Loops" },
    { id: "tutorial3.txt", name: "Tutorial 3 - Keys and enemies" }
  ]
});

const TutorialPresenter = defineComponent({
  name: "TutorialPresenter",

  setup() {
    const router = useRouter();

    function handleSelectTutorial(tutorialId) {
      if (!state.user) {
        router.push("/login");
        return;
      }

      router.push(`/tutorials/${tutorialId}/difficulty`);
    }

    function handleGoHome() {
      router.push("/home");
    }

    onMounted(() => {
      initAuthListener((user) => {
        state.user = user;

        if (!user) {
          router.push("/login");
        }
      });
    });

    return () => (
      <TutorialView
        tutorials={state.tutorials}
        onSelectTutorial={handleSelectTutorial}
        onGoHome={handleGoHome}
      />
    );
  }
});

export default TutorialPresenter;