import { defineComponent, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { UsernameView } from '../view/usernameView.jsx';
import { initAuthListener } from '../firebase/firebaseAuth.js';
import { doc, setDoc, getDoc } from 'firebase/firestore';
import { db } from '../firebase/firebase.js';

export const UsernamePresenter = defineComponent({
  name: "UsernamePresenter",

  setup() {
    const router = useRouter();

    onMounted(() => {
    initAuthListener(async function(user) {
      if (!user) {
        router.push("/login");
        return;
      }
      const userRef = doc(db, "users", user.uid);
      const snapshot = await getDoc(userRef);
      if (snapshot.exists() && snapshot.data().displayName) {
        router.push("/home");
      }
    });
  });

    async function handleSave(name) {
      initAuthListener(async function(user) {
        if (!user) {
          router.push("/login");
          return;
        }
        const userRef = doc(db, "users", user.uid);
        await setDoc(userRef, { displayName: name }, { merge: true });
        router.push("/home");
      });
    }

    return () => (
      <UsernameView onSave={handleSave} />
    );
  },
});