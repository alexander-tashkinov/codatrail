import { defineComponent, ref } from 'vue';
import { useRouter } from 'vue-router';
import { ColorPickerView } from '../view/colorPickerView.jsx';
import { initAuthListener } from '../firebase/firebaseAuth.js';
import { doc, setDoc } from 'firebase/firestore';
import { db } from '../firebase/firebase.js';

export const ColorPickerPresenter = defineComponent({
  name: "ColorPickerPresenter",

  setup() {
    const router = useRouter();
    const selectedColor = ref("");

    function handleSelectColor(colorId) {
      selectedColor.value = colorId;
    }

    async function handleSave() {
      initAuthListener(async function(user) {
        if (!user) {
          router.push("/login");
          return;
        }
        const userRef = doc(db, "users", user.uid);
        await setDoc(userRef, { robotColor: selectedColor.value }, { merge: true });
        router.push("/home");
      });
    }

    function handleBack() {
      router.push("/home");
    }

    return () => (
      <ColorPickerView
        selectedColor={selectedColor.value}
        onSelectColor={handleSelectColor}
        onSave={handleSave}
        onBack={handleBack}
      />
    );
  },
});