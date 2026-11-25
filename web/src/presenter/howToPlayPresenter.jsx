import { defineComponent } from "vue";
import { useRouter } from "vue-router";
import { HowToPlayView } from "../view/howToPlayView.jsx";

export const HowToPlayPresenter = defineComponent({
  name: "HowToPlayPresenter",

  setup() {
    const router = useRouter();

    function handleBack() {
      router.push("/home");
    }

    return () => (
      <HowToPlayView onBack={handleBack} />
    );
  }
});

export default HowToPlayPresenter;