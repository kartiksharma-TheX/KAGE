using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using Kage.Player;
using Kage.Save;
using Kage.Puzzles;

namespace Kage.Tests.PlayMode
{
    /// <summary>
    /// PlayMode tests for the vertical-slice gameplay systems. These run in the live game loop, so
    /// they exercise MonoBehaviour lifecycle, physics and coroutines — the things EditMode tests
    /// cannot reach.
    /// </summary>
    public class GameplaySystemsTests
    {
        [UnityTest]
        public IEnumerator Flashlight_DrainsBatteryWhileOn()
        {
            var go = new GameObject("Flashlight");
            go.AddComponent<Light>();
            var flashlight = go.AddComponent<Flashlight>();
            // Flashlight starts ON by default; battery begins full.
            yield return null;
            float start = flashlight.BatteryFraction;

            yield return new WaitForSeconds(0.5f);
            Assert.Less(flashlight.BatteryFraction, start, "battery should drain while on");
            Object.Destroy(go);
        }

        [UnityTest]
        public IEnumerator Flashlight_RechargesWhenOff()
        {
            var go = new GameObject("Flashlight");
            go.AddComponent<Light>();
            var flashlight = go.AddComponent<Flashlight>();

            // Drain it first (starts on), then switch off and confirm it recharges.
            yield return new WaitForSeconds(1f);
            float drained = flashlight.BatteryFraction;
            flashlight.SetOn(false);
            yield return new WaitForSeconds(0.5f);
            Assert.Greater(flashlight.BatteryFraction, drained, "battery should recharge while off");
            Object.Destroy(go);
        }

        [UnityTest]
        public IEnumerator FirstPersonController_ExistsAndReportsSpeed()
        {
            var go = new GameObject("Player");
            go.tag = "Player";
            go.AddComponent<CharacterController>();
            var controller = go.AddComponent<FirstPersonController>();

            yield return null;
            Assert.IsNotNull(controller);
            Assert.AreEqual(0f, controller.PlanarSpeed, "stationary player has zero speed");
            Object.Destroy(go);
        }

        [UnityTest]
        public IEnumerator Checkpoint_SavesOnPlayerEnter()
        {
            var player = new GameObject("Player");
            player.tag = "Player";
            player.AddComponent<CharacterController>();

            var cp = new GameObject("Checkpoint");
            var col = cp.AddComponent<BoxCollider>();
            col.isTrigger = true;
            var checkpoint = cp.AddComponent<Checkpoint>();

            // Teleport the player into the checkpoint volume and let physics fire the trigger.
            player.transform.position = cp.transform.position;
            yield return new WaitForSeconds(0.3f);

            // A save should now exist in slot 0.
            Assert.IsTrue(SaveSystem.HasAnySave(), "checkpoint should auto-save on enter");
            Object.Destroy(player);
            Object.Destroy(cp);
        }

        [UnityTest]
        public IEnumerator ReflectionPuzzle_MirrorMathIsInvolution()
        {
            var mirror = new GameObject("Mirror");
            mirror.transform.position = Vector3.zero;
            mirror.transform.rotation = Quaternion.identity; // plane facing +Z
            var puzzle = mirror.AddComponent<ReflectionPuzzle>();

            Vector3 p = new Vector3(1f, 2f, 3f);
            Vector3 mirrored = puzzle.MirrorPoint(p);
            // Mirroring twice returns the original point (reflection is an involution).
            Vector3 twice = puzzle.MirrorPoint(mirrored);
            Assert.AreEqual(p, twice, "double mirror should return the original point");
            Object.Destroy(mirror);
            yield return null;
        }
    }
}
