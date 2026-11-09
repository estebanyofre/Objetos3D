using System;
using UnityEditor;
using UnityEngine;

namespace CityCatalog.Editor
{
    internal sealed class HousePlanState : ScriptableObject
    {
        public HousePlan plan = new();
    }

    // Plano compartido por la ventana del constructor y el modo construcción de la escena.
    internal static class HouseSession
    {
        private const string SessionKey = "CityCatalog.HouseBuilder.Plan";
        private static HousePlanState state;
        private static string saved;

        // El argumento indica si el cambio llegó desde Deshacer o Rehacer.
        public static event Action<bool> Changed;
        public static string LoadError { get; private set; }

        public static HousePlanState State
        {
            get
            {
                if (state != null) return state;
                state = ScriptableObject.CreateInstance<HousePlanState>();
                state.hideFlags = HideFlags.HideAndDontSave;
                string draft = SessionState.GetString(SessionKey, "");
                if (draft.Length > 0)
                {
                    try { state.plan = HousePlan.Read(draft); }
                    catch (Exception exception) { LoadError = exception.Message; }
                }
                saved = JsonUtility.ToJson(state.plan);
                Undo.undoRedoPerformed -= OnUndo;
                Undo.undoRedoPerformed += OnUndo;
                return state;
            }
        }

        public static HousePlan Plan => State.plan;

        public static void Edit(string action, Action change)
        {
            Undo.RegisterCompleteObjectUndo(State, action);
            change();
            Notify(false);
        }

        private static void OnUndo()
        {
            if (state == null || JsonUtility.ToJson(state.plan) == saved) return;
            Notify(true);
        }

        private static void Notify(bool undo)
        {
            saved = JsonUtility.ToJson(Plan);
            SessionState.SetString(SessionKey, saved);
            Changed?.Invoke(undo);
        }
    }
}
