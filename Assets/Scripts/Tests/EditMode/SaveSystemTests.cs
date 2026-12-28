using NUnit.Framework;
using Kage.Save;

namespace Kage.Tests.EditMode
{
    /// <summary>
    /// EditMode tests for the save system: round-trip a slot, verify schema versioning, and confirm
    /// a newer-schema save is refused rather than silently loaded.
    /// </summary>
    public class SaveSystemTests
    {
        [Test]
        public void SaveThenLoad_RoundTripsCoreFields()
        {
            int slot = 91;
            var data = new SaveData
            {
                chapterId = "CH1_VILLAGE",
                checkpointId = "CH1_GATE",
                playerYaw = 123.5f,
                memoryFragments = new[] { "clue_a", "clue_b" },
                finalChoice = "look_back",
            };
            data.playerPosition = new float[] { 1f, 2f, 3f };

            Assert.IsTrue(SaveSystem.Save(slot, data));
            SaveData loaded = SaveSystem.Load(slot);

            Assert.IsNotNull(loaded);
            Assert.AreEqual("CH1_VILLAGE", loaded.chapterId);
            Assert.AreEqual("CH1_GATE", loaded.checkpointId);
            Assert.AreEqual(123.5f, loaded.playerYaw, 1e-4f);
            Assert.AreEqual(3, loaded.memoryFragments.Length);
            Assert.AreEqual("look_back", loaded.finalChoice);
        }

        [Test]
        public void Load_MissingSlot_ReturnsNull()
        {
            Assert.IsNull(SaveSystem.Load(123456));
        }

        [Test]
        public void Refuses_NewerSchema()
        {
            int slot = 92;
            var data = new SaveData { schemaVersion = SaveData.Current + 1, chapterId = "FUTURE" };
            Assert.IsTrue(SaveSystem.Save(slot, data));
            // The saved file is newer than Current, so Load must refuse it.
            Assert.IsNull(SaveSystem.Load(slot));
        }
    }
}
