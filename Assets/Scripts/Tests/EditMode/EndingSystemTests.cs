using NUnit.Framework;
using Kage.Core;

namespace Kage.Tests.EditMode
{
    public class EndingSystemTests
    {
        [SetUp]
        public void SetUp()
        {
            GameState.Flags.Clear();
        }

        [Test]
        public void EvaluateEnding_ReturnsNone_WhenNoFlagsSet()
        {
            Assert.AreEqual(KageEnding.None, EndingSystem.EvaluateEnding());
        }

        [Test]
        public void EvaluateEnding_ReturnsDawn_WhenMemoriesMirrorAndEscapeSet()
        {
            GameState.Flags.Set("memories_complete", true);
            GameState.Flags.Set("mirror_aligned", true);
            GameState.Flags.Set("shrine_escaped", true);

            Assert.AreEqual(KageEnding.Dawn, EndingSystem.EvaluateEnding());
        }

        [Test]
        public void EvaluateEnding_ReturnsEmptyVillage_WhenEscapedWithoutResolution()
        {
            GameState.Flags.Set("shrine_escaped", true);

            Assert.AreEqual(KageEnding.EmptyVillage, EndingSystem.EvaluateEnding());
        }

        [Test]
        public void EvaluateEnding_ReturnsLastReflection_WhenKageConfronted()
        {
            GameState.Flags.Set("kage_confronted", true);
            GameState.Flags.Set("shrine_escaped", true);

            Assert.AreEqual(KageEnding.LastReflection, EndingSystem.EvaluateEnding());
        }

        [Test]
        public void CommitEnding_SetsCorrespondingFlag()
        {
            EndingSystem.CommitEnding(KageEnding.Dawn);
            Assert.IsTrue(GameState.Flags.Has("ending_dawn"));
        }
    }
}
