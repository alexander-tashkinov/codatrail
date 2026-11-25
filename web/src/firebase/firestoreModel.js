/*
  firebaseModel.js

  Vad den här filen ska göra:
  - Vara ett gemensamt databaslager för Firestore.
  - Innehålla funktioner som läser och skriver appens data.

  Tanken:
  - Presenter -> Model -> firebaseModel -> Firestore
*/

import { exists } from "firebase/firestore/pipelines";
import { db } from "./firebase.js";
import {
  doc,
  collection,
  getDoc,
  getDocs,
  setDoc,
  updateDoc,
  deleteDoc,
  query,
  where
} from "firebase/firestore";

/* för debugging
window._fbModel = {
  getUserDocument,
  saveUserDocument,
  getAllLevels,
  createGameSession,
  getGameSession
}*/

/*
  USER DATA
  Funktioner för användarprofil och grunddata.
*/

const PROFILE_KEY_SYMBOLS = ["F", "L", "R"];

export function generateProfileKey(length = 4) {
  let key = "";
  for (let i = 0; i < length; i++) {
    key += PROFILE_KEY_SYMBOLS[Math.floor(Math.random() * PROFILE_KEY_SYMBOLS.length)];
  }
  return key;
}

async function isProfileKeyTaken(key, excludeUid) {
  const q = query(
    collection(db, "users"),
    where("profileKey", "==", key)
  );
  const snap = await getDocs(q);
  return snap.docs.some(d => d.id !== excludeUid);
}

export async function ensureUserProfileKey(uid, fallbackUserData = {}) {
  const existing = await getUserDocument(uid);
  if (existing?.profileKey) {
    return existing.profileKey;
  }

  let newKey;
  let attempts = 0;

  do {
    newKey = generateProfileKey(4);
    attempts++;
    const taken = await isProfileKeyTaken(newKey, uid);
    if (!taken) break;
  } while (attempts < 20);

  await saveUserDocument(uid, {
    ...fallbackUserData,
    profileKey: newKey,
  });

  return newKey;
}

export async function getUserDocument(uid) {
  // TODO: hämta users/{uid}
  const snap = await getDoc(doc(db, 'users', uid));
  return snap.exists() ? snap.data() : null;
}

export async function saveUserDocument(uid, userData) {
  // TODO: spara eller uppdatera users/{uid}
  await setDoc(doc(db, 'users', uid), userData, {merge: true});
}

/*
  PROGRESS
  Funktioner för sparad progress per level.
*/

export async function getLevelProgress(uid, levelId) {
  // TODO: hämta users/{uid}/progress/{levelId}
  const snap = await getDoc(doc(db, 'users', uid, 'progress', levelId));
  return snap.exists() ? snap.data() : null;
}

export async function saveLevelProgress(uid, levelId, progressData) {
  // TODO: spara users/{uid}/progress/{levelId}
  await setDoc(doc(db, 'users', uid, 'progress', levelId), progressData, {merge : true});
}

export async function getAllProgress(uid) {
  // TODO: hämta all progress för en användare
  const snap = await getDocs(collection(db, 'users', uid, 'progress'));
  return snap.docs.map(d => ({ id : d.id, ...d.data() }));
}

/*
  LEVELS
  Funktioner för att läsa leveldata från databasen.
*/

export async function getAllLevels() {
  // TODO: hämta alla levels från levels collection
  const snap = await getDocs(collection(db, 'levels'));
  return snap.docs.map(d => ({ id: d.id, ...d.data() }));
}

export async function getLevelById(levelId) {
  // TODO: hämta en specifik level från levels/{levelId}
  const snap = await getDoc(doc(db, 'levels', levelId));
  return snap.exists() ? { id: snap.id, ...snap.data() } : null;
}

/*
  GAME SESSIONS
  Funktioner för att skapa och läsa en aktiv session mellan hemsidan och Raspberry Pi.
*/

export async function createGameSession(uid, levelId, deviceId) {
  // TODO: skapa eller uppdatera gameSessions/{uid}
  await setDoc(doc(db, 'gameSessions', uid), {
    uid,
    levelId,
    deviceId,
    status: 'pending',   // pygame polls this to know when to start
    startedAt: new Date().toISOString()
  });
}

export async function getGameSession(uid) {
  // TODO: hämta gameSessions/{uid}
  const snap = await getDoc(doc(db, 'gameSessions', uid));
  return snap.exists() ? snap.data() : null;
}

export async function updateGameSession(uid, sessionData) {
  // TODO: uppdatera status/resultat för gameSessions/{uid}
  await updateDoc(doc(db, 'gameSessions', uid), sessionData);
}

/*
  GAME RESULTS
  Funktioner för att spara resultat från en spelomgång.
*/

export async function saveGameResult(uid, resultData) {
  // TODO: spara resultat i exempelvis gameResults/{uid}
  await setDoc(doc(db, 'gameResults', uid), {
    ...resultData,
    savedAt: new Date().toISOString()
  }, { merge: true })
}

export async function getLatestGameResult(uid) {
  // TODO: hämta senaste resultatet för användaren
  const snap = await getDoc(doc(db, 'gameResults', uid));
  return snap.exists() ? snap.data() : null;
}