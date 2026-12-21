namespace BrukerSprRemoteAPI
{
    /// <summary>
    /// <![CDATA[
    /// ## DockState
    ///
    /// These states describe whether a chip is docked.
    /// ]]>
    /// </summary>
    public enum DockState
    {
        /// <summary>
        /// Docking state is unknown.
        /// </summary>
        Unknown = -1,

        /// <summary>
        /// No chip is docked.
        /// </summary>
        Undocked = 0,

        /// <summary>
        /// A chip is docked.
        /// </summary>
        Docked = 1,
    }
}