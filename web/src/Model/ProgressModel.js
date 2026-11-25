/*
  ProgressModel.js

  - Skapat en modell för att spara och hämta spelarens progression.
  - Lagt progress under användaren så att varje spelare får sin egen sparade data.
  - Förberett för features som completed levels, stars, best score och senaste spelade bana.

  - All logik för sparad progress ska ligga i Model, inte i Presenter eller View.
  - Den här filen blir senare länken mellan webbsidan och spelets resultat från Raspberry Pi.
*/

import { db } from "../firebase/firebase.js";
import { doc, getDoc, setDoc, getDocs, collection } from "firebase/firestore";

export async function saveLevelProgress(uid, levelId, progressData) {
  const progressRef = doc(db, "users", uid, "progress", levelId);

  await setDoc(
    progressRef,
    {
      ...progressData,
      updatedAt: new Date().toISOString()
    },
    { merge: true }
  );
}

export async function getLevelProgress(uid, levelId) {
  const progressRef = doc(db, "users", uid, "progress", levelId);
  const snapshot = await getDoc(progressRef);

  if (!snapshot.exists()) {
    return null;
  }

  return snapshot.data();
}

export async function getAllProgress(uid) {
  const progressCollectionRef = collection(db, "users", uid, "progress");
  const snapshot = await getDocs(progressCollectionRef);

  return snapshot.docs.map(function mapDoc(docSnap) {
    return {
      id: docSnap.id,
      ...docSnap.data()
    };
  });
}

export async function saveCurrentLevel(uid, levelId) {
  const userRef = doc(db, "users", uid);

  await setDoc(
    userRef,
    {
      currentLevel: levelId,
      updatedAt: new Date().toISOString()
    },
    { merge: true }
  );
}

export async function getGlobalLeaderboard(){
  const usersSnapshot = await getDocs(collection(db, "users"));

  const leaderboard = [];

  for (const userDoc of usersSnapshot.docs){
    const uid = userDoc.id;
    const userData = userDoc.data();
    const name = userData.displayName || userData.email || "Unknown";

    const progressSnapshot = await getDocs(collection(db, "users", uid, "progress"));

    let totalScore = 0; 
    progressSnapshot.docs.forEach(function(docSnap){
      totalScore += docSnap.data().bestScore ?? 0;
    });

    if(totalScore > 0){
      leaderboard.push({ name, score: totalScore });
    }
  }

  leaderboard.sort(function(a, b){
    return b.score - a.score;
  });

  return leaderboard.slice(0, 4);

}