function ReelMode({ enabled, onChange }) {
  return (
    <label className="reel-toggle">
      <input
        checked={enabled}
        onChange={(event) => onChange(event.target.checked)}
        type="checkbox"
      />
      <span>Reel Mode</span>
    </label>
  );
}

export default ReelMode;
