using System.Collections.Generic;
using NUnit.Framework;
using Kage.Ai;

namespace Kage.Tests.EditMode
{
    /// <summary>
    /// Deterministic tests for the KAGE Observation → Imitation state machine. The machine must be
    /// pure: the same input sequence always yields the same state sequence, independent of time or
    /// RNG. These run in EditMode (no scene, no PlayMode) and are the first CI signal for the AI.
    /// </summary>
    public class ObservationImitationTests
    {
        private static KageObservation Obs(bool visible, bool looking, bool imitable, float dist = 0.5f)
            => new KageObservation
            {
                PlayerVisible = visible,
                PlayerLookingAtKage = looking,
                Distance = dist,
                HasImitableBehaviour = imitable,
            };

        [Test]
        public void StartsIdle_WhenNoObservation()
        {
            var k = new ObservationImitation();
            Assert.AreEqual(KageState.Idle, k.Step(Obs(false, false, false)));
        }

        [Test]
        public void GoesToObserving_WhenPlayerVisible()
        {
            var k = new ObservationImitation();
            Assert.AreEqual(KageState.Observing, k.Step(Obs(true, true, false)));
        }

        [Test]
        public void ArmsImitation_AfterSustainedObservation_WithImitableBehaviour()
        {
            var k = new ObservationImitation();
            k.Step(Obs(true, false, false));
            k.Step(Obs(true, false, false));
            Assert.AreEqual(KageState.Observing, k.Step(Obs(true, false, false)));
            // 4th tick: observe count reached, imitable behaviour present -> Imitating
            Assert.AreEqual(KageState.Imitating, k.Step(Obs(true, false, true)));
        }

        [Test]
        public void RequiresImitableBehaviour_ToLeaveObserving()
        {
            var k = new ObservationImitation();
            for (int i = 0; i < 10; i++)
                Assert.AreEqual(KageState.Observing, k.Step(Obs(true, false, false)));
        }

        [Test]
        public void Reveals_AfterSustainedImitation()
        {
            var k = new ObservationImitation();
            // Arm imitation
            for (int i = 0; i < ObservationImitation.ObserveTicksToImitate; i++)
                k.Step(Obs(true, false, true));
            Assert.AreEqual(KageState.Imitating, k.State);

            int remaining = ObservationImitation.ImitateTicksToReveal;
            KageState s;
            do { s = k.Step(Obs(true, false, true)); } while (--remaining > 0);
            Assert.AreEqual(KageState.Revealed, s);
        }

        [Test]
        public void FallsBackToObserving_WhenImitationBroken()
        {
            var k = new ObservationImitation();
            for (int i = 0; i < ObservationImitation.ObserveTicksToImitate; i++)
                k.Step(Obs(true, false, true));
            Assert.AreEqual(KageState.Imitating, k.State);

            // player vanishes mid-imitation -> back to Observing
            Assert.AreEqual(KageState.Observing, k.Step(Obs(false, false, false)));
        }

        [Test]
        public void Deterministic_SameSequence_SameResult()
        {
            var a = new ObservationImitation();
            var b = new ObservationImitation();
            var seq = new List<KageObservation>
            {
                Obs(true, false, false), Obs(true, false, false), Obs(true, false, true),
                Obs(true, false, true), Obs(true, false, true), Obs(true, false, true),
            };
            var statesA = new List<KageState>();
            var statesB = new List<KageState>();
            foreach (var o in seq) { statesA.Add(a.Step(o)); statesB.Add(b.Step(o)); }
            Assert.AreEqual(statesA, statesB);
        }
    }
}
